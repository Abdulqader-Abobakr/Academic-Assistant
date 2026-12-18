# نظام RAG  قائم على المستندات

## ما يفعله النظام

يستقبل النظام سؤالاً عربيًّا ويبحث في PDFs محددة مسبقاً، ويجمع النتائج الدلالية والكلمية، ويطلب من Gemini صياغة إجابة عربية مقيدة بالأدلة المسترجعة فقط. إذا لم تدعم الأدلة الإجابة، يعيد: «عذراً، لا أملك معلومات كافية للإجابة عن هذا السؤال.»

## آلية العمل المختصرة

1. استخراج صفحات PDF مع حفظ رقم الصفحة وتطبيق OCR عربي عند الحاجة.
2. التجزئة المتداخلة وتوليد معرفات وأسماء أجزاء المستندات.
3. توليد embeddings عبر Gemini وتخزينها في ChromaDB.
4. تخزين النص في SQLite FTS5 للبحث بالكلمات.
5. دمج Semantic وFTS5 عبر Reciprocal Rank Fusion.
6. توليد إجابة عربية والتحقق من أن كل مصدر وصفحة واقتباس ينتميان إلى الأجزاء المسترجعة.

## المتطلبات

- Linux وPython 3.11 أو أحدث.
- Node.js 20 أو أحدث وnpm.
- Tesseract OCR ودعم العربية اختيارياً للصفحات الممسوحة:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nodejs npm tesseract-ocr tesseract-ocr-ara
```

## الإعداد لأول مرة

```bash
cd /path/to/Rag
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
cp .env.example .env
cd frontend
npm install
npm run build
cd ..
```

احصل على Gemini API key من Google AI Studio، ثم ضع القيمة في `.env`:

```dotenv
GEMINI_API_KEY=ضع_المفتاح_هنا
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
GEMINI_GENERATION_MODEL=gemini-3.5-flash-lite
```

لا تضف `.env` إلى الأرشيف أو مستودع Git.

## إضافة المستندات والفهرسة

ضع ملفات PDF داخل مجلد `documents/` ثم نفذ:

```bash
source .venv/bin/activate
python scripts/ingest_documents.py
```

لإعادة بناء الفهارس بالكامل:

```bash
python scripts/ingest_documents.py --rebuild
```

تتجنب الفهرسة الاعتيادية المعالجة المتكررة للملفات غير المتغيرة. عند استبدال ملف، يعاد إدراجه عند تغيّر بصمته؛ وعند حذفه، يُزال من الفهارس.

## التشغيل

```bash
chmod +x start.sh
./start.sh
```

يفتح النموذج عند عنوان الواجهة الذي يطبعها Vite، ويمثل الخادم الخلفي على المنفذ 8000 افتراضياً. للتشغيل منفصل:

```bash
source .venv/bin/activate
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

وفي طرفية ثانية:

```bash
cd frontend
npm run dev
```

## استخدام واجهة الطالب

يكتب الطالب السؤال باللغة العربية ويرسل. تظهر الإجابة مع اسم الملف ورقم الصفحة واقتباس داعم عند توفره. لا يرفع الطالب مستندات ولا يدير إعدادات النظام.

## الاختبارات والبناء

```bash
source .venv/bin/activate
cd backend
pytest -q
cd ../frontend
npm run build
```

اختبارات Gemini تستعمل بدائل وهمية ولا تتحقق من المفاتيح الحية. لا تُعدْ التكامل الحي موثقاً إلا بعد نجاح طلب API فعلي.

## أخطاء شائعة

- `GEMINI_API_KEY غير مضبوط`: انسخ `.env.example` إلى `.env` واضبط المفتاح.
- لا توجد ملفات PDF: ضع ملفات `.pdf` في `documents/` وشغّل الفهرسة.
- فشل الفهرسة لملف: يظهر اسم الملف ورسالة الخطأ، ولا تُزال الفهارس القديمة بصورة تلقائية للملفات الناجحة.
- لا توجد معلومات كافية: قيد الأدلة لا يغيره غياب النص المحفوظ.
- خطأ Tesseract: تثبت الحزمة العربية `tesseract-ocr-ara` للصفحات الممسوحة.

## حدود النظام

لا يدعم المستخدم رفع مستندات أو تغييرها، ولا يوجد دليل خارجي. لا يمكن ضمان الإجابة إذا كانت PDF غير قابلة للاستخراج أو المخرجات غير واضحة، ويجب ألا يخمّن النظام النتيجة.
