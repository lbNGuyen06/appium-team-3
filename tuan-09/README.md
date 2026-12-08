# Tuần 9 — A2: đăng nhập nhanh và problem_user

Theo sheet, tuần này kiểm tra màn đăng nhập Swag Labs với tài khoản `problem_user`, nội dung danh mục và thao tác xem sản phẩm. Ba test bao phủ đăng nhập, chi tiết sản phẩm và cuộn danh mục; có ảnh toàn màn hình cùng ảnh riêng của thẻ sản phẩm.

```powershell
$env:ANDROID_UDID = 'emulator-5554'
.\.venv\Scripts\python.exe -m pytest tuan-09 -v --tb=short
```

Chạy riêng thư mục tuần 9 vì mỗi tuần có `conftest.py`/`helpers.py` riêng. Cần emulator và Appium server đang hoạt động; chưa có kết quả chạy thiết bị thực tế được ghi nhận.

