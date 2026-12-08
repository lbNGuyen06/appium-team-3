# Tuần 11 — A2: tổ chức Page Object

Tập trung locator trong `locators.py`, hành vi trang và vòng đời app trong `pages.py`. Bộ smoke kiểm tra lại A2 tuần 6–10: giỏ hàng, reset app state, logout, đăng nhập `problem_user`, chạy nền/mở lại và thanh thông báo.

Cài thêm plugin báo cáo nếu môi trường chưa có:

```powershell
.\.venv\Scripts\python.exe -m pip install "pytest-html>=4,<5"
```

Chạy ba lượt liên tiếp từ thư mục gốc dự án để kiểm tra độ ổn định và tạo ba báo cáo HTML:

```powershell
$env:ANDROID_UDID = 'emulator-5554'
1..3 | ForEach-Object {
  .\.venv\Scripts\python.exe -m pytest tuan-11 -v --tb=short --html="tuan-11\report-$_.html" --self-contained-html
  if ($LASTEXITCODE -ne 0) { throw "Lượt $_ thất bại" }
}
```

Thay `emulator-5554` bằng UDID thật từ `adb devices`. Ảnh kết quả lưu trong `tuan-11/anh/`, ảnh/XML khi lỗi trong `tuan-11/debug/`.

Kết quả ngày 09/12/2026 trên emulator Pixel_6 (Android 14): cả ba lượt đều `6 passed`, xem `report-1.html`, `report-2.html`, `report-3.html`.
