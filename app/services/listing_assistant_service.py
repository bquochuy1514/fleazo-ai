from typing import Literal

from fastapi import UploadFile
from google.genai import types
from pydantic import Field, create_model

from app.clients.backend_client import fetch_leaf_categories
from app.clients.gemini_client import generate_structured
from app.schemas.listing_assistant import ListingSuggestion

PROMPT_TEMPLATE = """Bạn là trợ lý đăng tin cho Fleazo — sàn thương mại điện tử đồ cũ dành cho sinh viên Việt Nam.
Dựa vào (các) ảnh sản phẩm được cung cấp, hãy đề xuất:
- title: PHẢI nêu chính xác tên thương hiệu + dòng máy/model cụ thể nếu nhận diện được từ ảnh (ví dụ "iPhone 13 Pro Max", "MacBook Air M2", "Samsung Galaxy S23 Ultra"), không dùng mô tả chung chung kiểu "điện thoại màu trắng đẹp". Chỉ khi ảnh quá mờ/thiếu góc để nhận diện model cụ thể thì mới dùng tên chung (thương hiệu + loại sản phẩm). Tiếng Việt, ngắn gọn.
- description: mô tả những gì quan sát được từ ảnh (loại sản phẩm, tình trạng bên ngoài, phụ kiện đi kèm nếu thấy), tiếng Việt. Không suy đoán thông tin không thể thấy từ ảnh (ví dụ tình trạng pin, lỗi ẩn bên trong, dung lượng bộ nhớ nếu không có chữ ghi rõ trên máy/hộp).
- categoryId: chọn ĐÚNG 1 category id từ danh sách hợp lệ bên dưới. Không tự tạo category mới.
Lưu ý: Phải mang tâm thế bạn là người bán, và bạn viết tiêu đề và mô tả cứ như bạn đang bán sản phẩm này vậy.
Danh sách category hợp lệ (id - tên):
{categories}
"""


async def suggest_listing(images: list[UploadFile]) -> ListingSuggestion:
    # 1. Fetch real leaf categories from fleazo-backend — never let the model invent one
    categories = await fetch_leaf_categories()
    if not categories:
        raise ValueError("Không lấy được danh sách category từ fleazo-backend")

    # 2. Build a response schema whose categoryId is constrained to real ids.
    # Gemini's schema format only supports string enum values, so the constrained
    # field is typed as a string Literal here and cast back to int afterward.
    category_ids = tuple(category.id for category in categories)
    category_id_strs = tuple(str(category_id) for category_id in category_ids)
    suggestion_schema = create_model(
        "ListingSuggestion",
        title=(str, Field(description="Tiêu đề tin đăng ngắn gọn, tiếng Việt")),
        description=(
            str,
            Field(description="Mô tả tình trạng quan sát được từ ảnh, tiếng Việt"),
        ),
        categoryId=(Literal[category_id_strs], Field(description="Category id hợp lệ")),
    )

    # 3. Read image bytes and build Gemini content parts
    image_parts = [
        types.Part.from_bytes(
            data=await image.read(),
            mime_type=image.content_type or "image/jpeg",
        )
        for image in images
    ]

    categories_text = "\n".join(f"{category.id} - {category.name}" for category in categories)
    prompt = PROMPT_TEMPLATE.format(categories=categories_text)

    # 4. Call Gemini with structured output constrained to the real category list
    result = await generate_structured(
        contents=[*image_parts, prompt],
        response_schema=suggestion_schema,
    )

    # 5. Defensive check — LLM output is an external boundary, don't fully trust the schema alone
    category_id = int(result.categoryId)
    if category_id not in category_ids:
        raise ValueError(f"Model trả về categoryId không hợp lệ: {result.categoryId}")

    return ListingSuggestion(
        title=result.title,
        description=result.description,
        categoryId=category_id,
    )
