<div align="center">
  <img src="https://raw.githubusercontent.com/ardavanshamroshan/forge-console/main/.github/readme/banner.png" alt="Forge Console" width="100%">
</div>

<p align="center"><a href="README.md">English</a> · <a href="README.md#commands">دستورها</a> · <a href="README.md#install">نصب</a></p>

<h1 dir="rtl" lang="fa">ابزار خط فرمان Forge Console</h1>

<p dir="rtl" lang="fa">این ابزار را با پایتون و Typer و با الهام از Artisan لاراول ساختم. می‌خواستم هنگام افزودن یک قابلیت، فایل‌های ماژول از ابتدا در مسیر درست ساخته شوند. با همین ابزار می‌توانید مدل و کنترلر بسازید، مسیرهای API را ببینید و تغییرات پایگاه داده را اجرا کنید یا برگردانید.</p>

<h2 dir="rtl" lang="fa">افزودن ماژول دوره‌ها</h2>

<p dir="rtl" lang="fa">دستورها را در پوشهٔ اصلی برنامه‌ای که با <a href="https://github.com/ardavanshamroshan/forge-kit/blob/main/README.fa.md">Forge Kit</a> ساخته‌اید اجرا کنید. ابتدا فهرست ماژول‌ها را بخوانید. اگر <code dir="ltr">courses</code> در آن هست، برای ماژول تازه نام دیگری انتخاب کنید.</p>

```bash
uv run python -m app.console module:list
uv run python -m app.console module:make courses
uv run python -m app.console module:list
```

<p dir="rtl" lang="fa">در فهرست دوم، ماژول تازه باید فعال باشد. مسیرهای API را در <code dir="ltr">modules/courses/routes/</code>، منطق برنامه را در <code dir="ltr">modules/courses/app/</code> و فایل‌های تغییر پایگاه داده را در <code dir="ltr">modules/courses/database/</code> می‌بینید.</p>

<p dir="rtl" lang="fa">قالب‌های ساخت فایل در این مخزن قرار دارند. اگر قالبی را ویرایش کنید، تغییر در ماژول‌های بعدی دیده می‌شود و فایل‌های موجود دست‌نخورده می‌مانند.</p>
