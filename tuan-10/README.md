# Tuần 10 — A2: chạy nền và thanh thông báo

Theo sheet: đưa Swag Labs xuống nền, mở lại ứng dụng, mở thanh thông báo Android rồi quay về màn hiện tại. Bài kiểm tra trạng thái ứng dụng và activity sau mỗi thao tác.

```powershell
$env:ANDROID_UDID = 'emulator-5554'
.\.venv\Scripts\python.exe -m pytest tuan-10 -v --tb=short
```

Chạy riêng tuần 10 trên emulator Android và Appium server. Ảnh lưu trong `tuan-10/anh/`. Chưa có kết quả chạy thiết bị thực tế được ghi nhận.
