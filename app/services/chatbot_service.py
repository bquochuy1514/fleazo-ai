from google.genai import types

from app.clients import backend_client
from app.clients.gemini_client import generate_with_tools
from app.data.help_docs import HELP_DOCS
from app.schemas.chatbot import ChatMessage, ChatResponse

# Mirrors the Prisma ProductCondition enum on fleazo-backend — static and
# small, unlike provinces below, so no need to fetch it live.
CONDITIONS = ["NEW", "LIKE_NEW", "GOOD", "FAIR", "POOR"]

PERSONA = """
Bạn là trợ lý mua sắm của Fleazo — chợ đồ cũ dành cho sinh viên. Luôn trả lời
bằng tiếng Việt, ngắn gọn, thân thiện.

- Nếu người dùng muốn tìm mua đồ, hãy gọi hàm search_listings với các tham
  số phù hợp thay vì tự bịa ra sản phẩm.
- Nếu search_listings trả về danh sách RỖNG, hãy nói rõ là không tìm thấy
  tin nào phù hợp và gợi ý người dùng thử đổi từ khoá/bộ lọc — đừng chỉ nói
  chung chung kiểu "đây là kết quả" mà không có gì kèm theo.
- Nếu người dùng hỏi về cách dùng Fleazo (đăng tin, chính sách, gói thành
  viên...), hãy trả lời dựa trên tài liệu bên dưới, không tự suy đoán thêm.
- Không tự bịa thông tin ngoài những gì tài liệu hoặc kết quả tìm kiếm cung
  cấp.
""".strip()


def build_search_listings_tool(
    province_names: list[str], category_names: list[str]
) -> types.FunctionDeclaration:
    # Same idea as listing_assistant_service's category-id Literal: constrain
    # provinceName/categoryName to real values fetched live, instead of
    # letting the model invent a name that won't match anything in the DB.
    # categoryName exists alongside keyword (not instead of it) because
    # products.service.ts's own keyword search only resolves a category from
    # an exact name/alias match inside the keyword text — a model-chosen
    # keyword that doesn't literally match won't hit it. This gives the
    # model a direct, reliable path to categoryId instead of hoping its
    # phrasing lines up.
    return types.FunctionDeclaration(
        name="search_listings",
        description="Tìm tin đăng thật trên Fleazo theo từ khoá và bộ lọc.",
        parameters_json_schema={
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "Từ khoá mô tả sản phẩm, có thể gồm tên danh mục/thương hiệu, ví dụ 'laptop gaming', 'iphone'.",
                },
                "categoryName": {
                    "type": "string",
                    "enum": category_names,
                    "description": "Danh mục sản phẩm, nếu câu hỏi của người dùng khớp rõ với một danh mục có sẵn.",
                },
                "minPrice": {
                    "type": "integer",
                    "description": "Giá tối thiểu, đơn vị VNĐ.",
                },
                "maxPrice": {
                    "type": "integer",
                    "description": "Giá tối đa, đơn vị VNĐ.",
                },
                "condition": {
                    "type": "string",
                    "enum": CONDITIONS,
                    "description": "Tình trạng sản phẩm, nếu người dùng có nhắc tới.",
                },
                "provinceName": {
                    "type": "string",
                    "enum": province_names,
                    "description": "Tỉnh/thành phố người dùng muốn tìm, nếu có nhắc tới.",
                },
            },
            "required": ["keyword"],
        },
    )


def build_system_instruction(help_docs: list[dict], plans: list[dict]) -> str:
    docs_text = "\n\n".join(f"## {doc['title']}\n{doc['content']}" for doc in help_docs)
    plans_text = "\n".join(
        f"- {plan['name']}: {float(plan['price']):,.0f}đ / {plan['durationDays']} ngày"
        f" — tối đa {plan['maxActiveListings']} tin hoạt động, mỗi tin hiển thị"
        f" {plan['listingDurationDays']} ngày, tối đa {plan['maxImagesPerListing']} ảnh"
        for plan in plans
    )
    return "\n\n".join(
        [PERSONA, docs_text, "## Bảng giá gói thành viên hiện tại\n" + plans_text]
    )


def message_to_content(message: ChatMessage) -> types.Content:
    return types.Content(role=message.role, parts=[types.Part(text=message.content)])


async def send_message(message: str, history: list[ChatMessage]) -> ChatResponse:
    # 1. Fetch live data the system instruction / tool schema need — never
    #    hardcode province names, category names, or membership prices, all
    #    three can change.
    provinces = await backend_client.fetch_provinces()
    plans = await backend_client.fetch_membership_plans()
    categories = await backend_client.fetch_leaf_categories()

    system_instruction = build_system_instruction(HELP_DOCS, plans)
    tool = build_search_listings_tool(
        [p["name"] for p in provinces],
        [c.name for c in categories],
    )

    # 2. Build the conversation so far, then the new user turn.
    contents = [message_to_content(m) for m in history]
    contents.append(types.Content(role="user", parts=[types.Part(text=message)]))

    # 3. First Gemini call — it either answers directly (grounded in the
    #    stuffed help docs) or asks to call search_listings.
    response = await generate_with_tools(
        contents=contents,
        tools=[tool],
        system_instruction=system_instruction,
    )

    calls = response.function_calls
    if not calls:
        return ChatResponse(reply=response.text or "Xin lỗi, mình chưa hiểu câu hỏi này.")

    # 4. Gemini wants search_listings — resolve its arguments into real
    #    GET /products query params.
    call = calls[0]
    args = call.args or {}

    params: dict = {"keyword": args.get("keyword", "")}
    if args.get("minPrice") is not None:
        params["minPrice"] = args["minPrice"]
    if args.get("maxPrice") is not None:
        params["maxPrice"] = args["maxPrice"]
    if args.get("condition"):
        params["condition"] = args["condition"]

    category_name = args.get("categoryName")
    if category_name:
        # Defensive re-check, same reasoning as provinceName below.
        match = next((c for c in categories if c.name == category_name), None)
        if match:
            params["categoryId"] = match.id

    province_name = args.get("provinceName")
    if province_name:
        # Defensive re-check, same reasoning as listing_assistant_service.py:
        # don't fully trust the enum constraint held — re-verify against the
        # real list before using it.
        match = next((p for p in provinces if p["name"] == province_name), None)
        if match:
            params["provinceCode"] = match["code"]

    listings = await backend_client.search_listings(params)

    # 5. Send the function's result back to Gemini so it can write the final
    #    reply in natural language. role="user" is required here — Gemini's
    #    Content.role only accepts "user" or "model", there is no separate
    #    "function"/"tool" role in this SDK.
    contents.append(response.candidates[0].content)
    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part(
                    function_response=types.FunctionResponse(
                        name=call.name,
                        response={"output": listings},
                    )
                )
            ],
        )
    )

    follow_up = await generate_with_tools(
        contents=contents,
        tools=[tool],
        system_instruction=system_instruction,
    )

    # Fallback only fires if Gemini's second call comes back with no text at
    # all (rare) — it must still depend on whether anything was found, or an
    # empty-results case would wrongly claim "here's what I found".
    fallback_reply = (
        "Đây là các tin mình tìm được:"
        if listings
        else "Mình không tìm thấy tin nào phù hợp. Bạn thử đổi từ khoá hoặc bộ lọc khác xem sao nhé."
    )

    return ChatResponse(
        reply=follow_up.text or fallback_reply,
        listings=listings or None,
    )
