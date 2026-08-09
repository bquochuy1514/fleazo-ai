# Mirrors real content pages on fleazo-frontend (huong-dan-dang-tin,
# gioi-thieu, lien-he) — hand-kept in sync, not fetched/retrieved. All of
# it gets stuffed into the system instruction on every request (see
# chatbot_service.py) — there's no retrieval step, so keep this list short
# enough to fit comfortably in a prompt.
#
# Membership pricing/limits are deliberately NOT hardcoded here — that part
# is fetched live (fetch_membership_plans() in backend_client.py) and
# appended alongside these docs at request time, so numbers never go stale.
HELP_DOCS = [
    {
        # Mirrors fleazo-frontend's real /huong-dan-dang-tin page — keep
        # these two in sync if either changes.
        "title": "Cách đăng tin trên Fleazo",
        "content": """
1. Hoàn thiện hồ sơ cá nhân: số điện thoại, khu vực (tỉnh/thành, phường/xã),
   và đặt mật khẩu — bắt buộc phải đủ 3 mục này thì tin mới được gửi duyệt
   công khai (tin lưu nháp thì chưa cần).
2. Vào trang "Đăng tin", tải lên ảnh sản phẩm (số lượng ảnh tối đa tuỳ theo
   gói thành viên đang dùng), điền tiêu đề, mô tả, giá, tình trạng, danh mục
   và khu vực. Ảnh đầu tiên là ảnh bìa hiển thị trong kết quả tìm kiếm.
3. (Tuỳ chọn) Sau khi tải ảnh, có thể bấm "Nhờ AI gợi ý" để tự động điền
   tiêu đề/mô tả/danh mục dựa trên ảnh, vẫn nên đọc lại trước khi đăng.
4. Chọn "Lưu nháp" (không cần đủ hồ sơ, không bắt buộc có ảnh) hoặc "Đăng
   tin" để gửi duyệt ngay (cần ít nhất 1 ảnh và hồ sơ đã hoàn thiện).
5. Tin ở trạng thái "Chờ duyệt" cho tới khi quản trị viên xem xét. Được
   duyệt thì tin hiển thị công khai và bắt đầu tính thời hạn hiển thị. Bị
   từ chối thì có lý do cụ thể trong "Quản lý tin" — sửa lại nội dung và
   đăng một tin mới, tin bị từ chối không gửi duyệt lại được.

Xem hướng dẫn đầy đủ tại trang "Hướng dẫn đăng tin" (/huong-dan-dang-tin).
""".strip(),
    },
    {
        "title": "Chính sách giao dịch & an toàn",
        "content": """
Fleazo là nơi kết nối người mua và người bán, không giữ tiền hộ và không
đứng ra xử lý thanh toán giữa hai bên — tiền được trao đổi trực tiếp khi gặp
mặt hoặc theo thoả thuận riêng giữa người mua và người bán.

Một vài lưu ý an toàn:
- Nên gặp mặt ở nơi công cộng, đông người khi giao dịch.
- Kiểm tra kỹ sản phẩm trước khi thanh toán.
- Sau khi đã nhắn tin trao đổi với người bán, người mua có thể đánh giá
  người bán (sao + nhận xét) — đây là uy tín gắn liền với người bán, không
  phải với riêng một sản phẩm. Xem chi tiết cách đánh giá bên dưới.
""".strip(),
    },
    {
        "title": "Gói thành viên",
        "content": """
Fleazo có nhiều gói thành viên khác nhau, khác nhau ở 3 điểm: số tin đăng
được hoạt động cùng lúc, số ngày mỗi tin hiển thị trước khi hết hạn, và số
ảnh tối đa mỗi tin. Gói mặc định (miễn phí) có giới hạn thấp nhất; nâng cấp
gói để đăng được nhiều tin hơn.

(Giá và thông số chi tiết của từng gói hiện tại được liệt kê ngay bên dưới.)
""".strip(),
    },
    {
        # Mirrors fleazo-frontend's /gioi-thieu page — keep these two in
        # sync if either changes.
        "title": "Về Fleazo",
        "content": """
Fleazo là chợ đồ cũ dành riêng cho sinh viên — nơi đồ không dùng nữa của
người này (sách, laptop, xe đạp, quạt máy...) tìm được đúng người đang cần,
trong phạm vi khu vực/trường của người dùng.

- Sinh viên, cho sinh viên: người mua và người bán đều quanh khu vực trường.
- Không qua trung gian: nhắn tin trực tiếp, tự hẹn gặp và chốt giá — Fleazo
  không giữ tiền, không thu phí giao dịch.
- AI hỗ trợ đăng tin: tải ảnh lên, AI gợi ý tiêu đề, mô tả và danh mục.
- Linh hoạt theo nhu cầu: đăng tin cơ bản miễn phí, có gói thành viên khi
  cần đăng nhiều hơn hoặc hiển thị lâu hơn.

Fleazo do một người phát triển: Bùi Quốc Huy (sinh viên Trường Đại học Công
nghệ Thông tin, Đại học Quốc gia Thành phố Hồ Chí Minh).

Xem đầy đủ tại trang "Giới thiệu" (/gioi-thieu).
""".strip(),
    },
    {
        # Mirrors fleazo-frontend's /lien-he page — keep these two in sync
        # if either changes.
        "title": "Liên hệ & hỗ trợ",
        "content": """
Fleazo hiện do một người vận hành, tên là Bùi Quốc Huy, là sinh viên trường 
Đại Học Công Nghệ Thông Tin - ĐHQG TP.HCM,
nên mọi câu hỏi, báo lỗi hay góp ý đều
liên hệ qua email: bquochuy260405@gmail.com (thường phản hồi trong 1-2
ngày). Cũng có thể tìm thấy trên GitHub, LinkedIn và Facebook (xem trang
"Liên hệ" hoặc chân trang web).

Nếu người dùng hỏi cách liên hệ/báo lỗi/góp ý, hãy hướng họ tới trang
"Liên hệ" (/lien-he) hoặc đưa thẳng email trên.
""".strip(),
    },
]
