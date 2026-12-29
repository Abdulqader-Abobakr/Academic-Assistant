# المساعد الاكاديمي

نظام ذكي للإجابة عن أسئلة الطلاب باللغة العربية، بالاعتماد حصرياً على مجموعة محددة مسبقاً من ملفات PDF الرسمية التابعة لجامعة واحدة، باستخدام تقنية **التوليد المعزز بالاسترجاع (RAG)**.

يهدف المشروع إلى تسهيل الوصول إلى المعلومات الأكاديمية الواردة في المستندات، من خلال واجهة محادثة بسيطة، مع التركيز على دقة الإجابات والاعتماد على المصادر المعتمدة.

---

## نبذة عن المشروع

يتيح النظام للطالب طرح أسئلته باللغة العربية، ثم يبحث في المستندات المتاحة عن المعلومات ذات الصلة، ويستخدم نموذج الذكاء الاصطناعي لصياغة إجابة تستند إلى المحتوى المسترجع.

يعتمد النظام على سياق جامعة واحدة محددة مسبقاً، لذلك لا يحتاج الطالب إلى تحديد الجامعة عند طرح الأسئلة.

ولا يعمل النظام باعتباره روبوت محادثة عاماً؛ إذ لا يجيب عن المعلومات الأكاديمية اعتماداً على المعرفة العامة أو مصادر خارجية.

**المبدأ الأساسي: لا إجابة دون دليل كافٍ من المستندات المعتمدة.**

## المميزات

- واجهة محادثة باللغة العربية مع دعم اتجاه الكتابة من اليمين إلى اليسار (RTL).
- الإجابة عن الأسئلة بالاعتماد على مستندات PDF محددة مسبقاً.
- الاسترجاع الهجين الذي يجمع بين البحث الدلالي والبحث بالكلمات المفتاحية.
- استخدام Gemini لفهم الأسئلة وتوليد الإجابات.
- فهم الأسئلة اللاحقة بالاستفادة من سياق المحادثة.
- طلب التوضيح عندما يكون السؤال غامضاً.
- التعامل مع المعلومات غير المتوفرة دون اختلاق إجابات.
- التحقق الداخلي من الأدلة والاستشهادات.
- الحفاظ على سرية أسماء الملفات وأرقام الصفحات وبيانات المصادر الداخلية.
- بنية بسيطة تفصل بين الواجهة الأمامية والواجهة الخلفية.

## كيف يعمل النظام؟

يعتمد المشروع على مسار معالجة واسترجاع يتكون من المراحل التالية:

1. **معالجة المستندات:** استخراج النصوص من ملفات PDF، واستخدام OCR عند الحاجة.
2. **تقسيم النصوص:** تحويل المحتوى إلى مقاطع نصية مع الاحتفاظ بمعلومات المستند والصفحة داخلياً.
3. **إنشاء التضمينات:** استخدام نموذج Gemini لإنشاء التمثيلات الدلالية للنصوص.
4. **الفهرسة:** تخزين المتجهات في ChromaDB والنصوص القابلة للبحث في SQLite FTS5.
5. **استرجاع المعلومات:** البحث الدلالي والبحث بالكلمات المفتاحية ودمج النتائج باستخدام RRF.
6. **توليد الإجابة:** إرسال السؤال والأدلة المسترجعة إلى Gemini لصياغة إجابة عربية.
7. **التحقق:** التحقق داخلياً من ارتباط الإجابة بالمصادر المتاحة قبل إعادتها للطالب.

## التقنيات المستخدمة

| المجال | التقنية |
|---|---|
| لغة Backend | Python |
| إطار Backend | FastAPI |
| الواجهة الأمامية | React |
| أداة بناء الواجهة | Vite |
| لغة Frontend | JavaScript |
| قاعدة البيانات | SQLite |
| قاعدة البيانات المتجهية | ChromaDB |
| البحث النصي | SQLite FTS5 |
| دمج نتائج البحث | Reciprocal Rank Fusion (RRF) |
| معالجة PDF | PyMuPDF |
| التعرف الضوئي على النصوص | Tesseract OCR |
| الذكاء الاصطناعي | Google Gemini API |
| نموذج التضمين | gemini-embedding-001 |
| إدارة قاعدة البيانات | SQLAlchemy وAlembic |

## بنية المشروع

```text
simple-rag/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── documents/
│   │   ├── retrieval/
│   │   ├── answering/
│   │   └── main.py
│   ├── tests/
│   └── alembic/
│
├── frontend/
│   └── src/
│
├── documents/
├── storage/
├── scripts/
├── .env.example
├── start.sh
├── README.md
└── LICENSE
```

## متطلبات التشغيل

قبل تشغيل المشروع، تأكد من توفر:

- Python 3.11 أو أحدث.
- Node.js وnpm.
- uv لإدارة بيئة Python والاعتماديات.
- مفتاح Google Gemini API.
- Tesseract OCR مع بيانات اللغة العربية عند الحاجة إلى معالجة المستندات الممسوحة ضوئياً.

## الإعداد والتشغيل

### 1. استنساخ المستودع

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

استبدل `USERNAME/REPOSITORY` بعنوان المستودع الفعلي.

### 2. إعداد متغيرات البيئة

انسخ ملف البيئة النموذجي:

```bash
cp .env.example .env
```

أضف مفتاح Gemini API إلى ملف `.env`، وأكمل الإعدادات المطلوبة.

### 3. تثبيت اعتماديات Backend

```bash
uv sync
```

### 4. تثبيت اعتماديات Frontend

```bash
cd frontend
npm install
cd ..
```

### 5. إضافة المستندات

ضع ملفات PDF المعتمدة داخل مجلد:

```text
documents/
```

### 6. فهرسة المستندات

شغّل سكربت الفهرسة المتوفر في المشروع:

```bash
uv run python scripts/ingest_documents.py
```

### 7. تشغيل النظام

```bash
uv run python scripts/dev.py
```

بعد التشغيل، افتح عنوان الواجهة الأمامية الذي يظهر في الطرفية.

## الاختبارات

لتشغيل اختبارات Backend:

```bash
uv run python -m pytest backend/tests -v
```

تستخدم الاختبارات استجابات وهمية لخدمات الذكاء الاصطناعي عند الحاجة، لذلك لا تعني نتيجة الاختبارات وحدها نجاح الاتصال الفعلي بخدمة Gemini.

## الخصوصية

يهتم المشروع بالفصل بين المعلومات الداخلية المستخدمة للتحقق من الإجابات والمعلومات المعروضة للطلاب.

تُستخدم أسماء المستندات وأرقام الصفحات والمقتطفات داخلياً للتحقق من الأدلة، ولا تُعرض ضمن استجابات المحادثة الموجهة للطلاب.

كما لا يتطلب النظام إنشاء حسابات للطلاب أو إرسال مستنداتهم الشخصية.

## حدود النظام

- يقتصر نطاق الإجابات على محتوى ملفات PDF المعتمدة.
- لا يقدم معلومات من الإنترنت أو مصادر خارجية.
- لا يقدم إرشادات أكاديمية غير مدعومة بالمستندات.
- لا يضمن الإجابة عن الأسئلة التي لا تغطيها الوثائق.
- تعتمد دقة الإجابات على جودة المستندات واستخراج النصوص والاسترجاع.

## حالة المشروع

يُطوّر المشروع بوصفه نظاماً خفيفاً للأسئلة والأجوبة المعتمدة على المستندات، مع التركيز على دقة الاسترجاع وصحة الإجابات وسرية بيانات المصادر.

## الترخيص

يخضع المشروع لترخيص [MIT](LICENSE)، ما لم يحدد ملف الترخيص المرفق خلاف ذلك.





# Academic Assistant

An intelligent Arabic Q&A system for students, grounded exclusively in a predefined set of official PDF documents from a single university using Retrieval-Augmented Generation (RAG).

The project aims to make academic information contained in official documents easily accessible through a simple chat interface, with a focus on answer accuracy and strict adherence to approved sources.

## About the Project

The system allows students to ask questions in Arabic, searches the available documents for relevant information, and uses an AI model to formulate an answer based strictly on the retrieved content.

Because the system operates within the context of a single predefined university, students do not need to specify the university when asking questions.

It does not function as a general-purpose chatbot; it never answers academic questions using general knowledge or external sources.

**Core Principle:** No answer without sufficient evidence from the approved documents.

## Features

- Arabic chat interface with full right-to-left (RTL) support.
- Question answering grounded strictly in predefined PDF documents.
- Hybrid retrieval combining semantic search and keyword search.
- Powered by Gemini for question understanding and answer generation.
- Context-aware handling of follow-up questions across the conversation.
- Requests clarification when a student's question is ambiguous.
- Handles unavailable information gracefully without fabricating answers.
- Internal verification of evidence and citations.
- Keeps file names, page numbers, and internal source metadata confidential.
- Clean, lightweight architecture separating the frontend and backend.

## How It Works

The project follows a processing and retrieval pipeline consisting of the following stages:

1. **Document Processing:** Extracts text from PDF files, applying OCR when needed.
2. **Text Chunking:** Splits content into text chunks while retaining document and page metadata internally.
3. **Embedding Generation:** Uses the Gemini embedding model to create semantic representations of the text.
4. **Indexing:** Stores vectors in ChromaDB and searchable text in SQLite FTS5.
5. **Information Retrieval:** Runs semantic search and keyword search, then merges results using Reciprocal Rank Fusion (RRF).
6. **Answer Generation:** Sends the question and retrieved evidence to Gemini to formulate a grounded Arabic response.
7. **Verification:** Internally validates that the answer is supported by available sources before returning it to the student.

## Tech Stack

| Category | Technology |
| --- | --- |
| Backend Language | Python |
| Backend Framework | FastAPI |
| Frontend Framework | React |
| Frontend Build Tool | Vite |
| Frontend Language | JavaScript |
| Database | SQLite |
| Vector Database | ChromaDB |
| Full-Text Search | SQLite FTS5 |
| Rank Fusion | Reciprocal Rank Fusion (RRF) |
| PDF Processing | PyMuPDF |
| Optical Character Recognition | Tesseract OCR |
| AI / LLM | Google Gemini API |
| Embedding Model | `gemini-embedding-001` |
| Database Management | SQLAlchemy & Alembic |

## Project Structure

```text
simple-rag/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── documents/
│   │   ├── retrieval/
│   │   ├── answering/
│   │   └── main.py
│   ├── tests/
│   └── alembic/
│
├── frontend/
│   └── src/
│
├── documents/
├── storage/
├── scripts/
├── .env.example
├── start.sh
├── README.md
└── LICENSE
```

## Prerequisites

Before running the project, make sure you have:

- Python 3.11 or later.
- Node.js and npm.
- `uv` for managing the Python environment and dependencies.
- A Google Gemini API key.
- Tesseract OCR with Arabic language data (if processing scanned documents).

## Setup and Running

### 1. Clone the Repository

```bash
git clone [https://github.com/USERNAME/REPOSITORY.git](https://github.com/USERNAME/REPOSITORY.git)
cd REPOSITORY
```

Replace `USERNAME/REPOSITORY` with your actual repository path.

### 2. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Add your Gemini API key to the `.env` file and complete the required settings.

### 3. Install Backend Dependencies

```bash
uv sync
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

### 5. Add Documents

Place the approved PDF files inside the following folder:

```text
documents/
```

### 6. Index the Documents

Run the ingestion script included in the project:

```bash
uv run python scripts/ingest_documents.py
```

### 7. Start the System

```bash
uv run python scripts/dev.py
```

Once started, open the frontend URL displayed in the terminal.

## Testing

To run the backend tests:

```bash
uv run python -m pytest backend/tests -v
```

Tests use mocked responses for AI services where needed, so passing tests alone do not verify live connectivity with the Gemini API.

## Privacy

The project separates internal verification data from the information shown to students.

Document names, page numbers, and source snippets are used strictly internally to verify evidence and are never exposed in chat responses shown to students.

Additionally, the system does not require students to create accounts or upload personal documents.

## System Limitations

- Answers are strictly limited to the contents of the approved PDF files.
- Does not retrieve information from the internet or external sources.
- Does not provide academic advice unsupported by the documents.
- Cannot guarantee answers to questions not covered in the documentation.
- Answer accuracy depends on document quality, text extraction, and retrieval performance.

## Project Status

This project is actively developed as a lightweight, document-grounded Q&A system focused on retrieval accuracy, answer reliability, and source metadata confidentiality.

## License

This project is licensed under the MIT License, unless otherwise specified in the included `LICENSE` file.
