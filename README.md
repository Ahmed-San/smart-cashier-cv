# Smart Cashier CV

نظام كاشير ذكي يعتمد على الرؤية الحاسوبية للتعرّف على المنتجات من بث الكاميرا المباشر، مع واجهة ويب وواجهة API مستقلة.

> **حالة المشروع:** هيكل تأسيسي (Foundation / MVP scaffold). إدارة المنتجات الأساسية وتشغيل الكاميرا وواجهات API موجودة. نموذج التعرّف الفعلي لم يُربط بعد؛ لذلك لن يدّعي التطبيق التعرّف على المنتجات قبل تدريب النموذج وتجهيزه.

## الفكرة الحالية

1. تسجيل بيانات المنتجات في كتالوج المتجر.
2. تشغيل كاميرا المتصفح وعرض بث مباشر.
3. إرسال إطارات مؤقتة من البث إلى واجهة التعرّف دون حفظ الصور على الخادم.
4. إرجاع المنتج المرشح ودرجة الثقة بعد ربط نموذج Computer Vision.
5. تأكيد المنتج قبل إضافته إلى سلة البيع؛ لا نضيف المنتج تلقائيًا من كل إطار حتى لا تتكرر الكمية.

لا يوجد اعتماد على خدمة أو مكتبة مخصصة لقراءة الباركود. كما أن استخراج إطار مؤقت من فيديو الكاميرا لا يعني طلب صورة ثابتة من المستخدم أو حفظها.

## بنية المستودع

```text
smart-cashier-cv/
├── backend/                 # FastAPI: المنتجات والصحة والتعرّف
│   ├── app/
│   │   ├── api/routes/       # مسارات HTTP
│   │   ├── core/             # إعدادات التطبيق
│   │   ├── db/               # SQLite والتهيئة
│   │   ├── schemas/          # نماذج الطلبات والاستجابات
│   │   └── services/         # منطق التعرّف
│   └── tests/
├── frontend/                # صفحة الويب والكاميرا
├── notebooks/               # دفاتر Google Colab
├── scripts/                 # أدوات تجهيز وفحص البيانات
├── data/                    # بيانات محلية (مستثناة من Git)
├── models/                  # النماذج المدربة (مستثناة من Git)
└── docs/                    # قرارات التصميم وخطة العمل
```

## المتطلبات

- Python 3.10 أو أحدث (يفضّل Python 3.11).
- متصفح حديث يدعم `getUserMedia`.
- كاميرا متصلة أو كاميرا الهاتف عند فتح صفحة الويب من سياق آمن (`HTTPS` أو `localhost`).
- Google Colab لتجارب تدريب النماذج.

## التشغيل محليًا

### 1. إنشاء بيئة Python وتثبيت الاعتماديات

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. تشغيل Backend

من المجلد الرئيسي للمشروع:

```bash
uvicorn backend.app.main:app --reload
```

- API: <http://127.0.0.1:8000>
- Swagger UI: <http://127.0.0.1:8000/docs>
- Health: <http://127.0.0.1:8000/api/v1/health>

يُنشئ التطبيق قاعدة SQLite محلية في `data/smart_cashier.db` عند التشغيل.

### 3. تشغيل Frontend

في نافذة طرفية ثانية:

```bash
python -m http.server 5500 --directory frontend
```

ثم افتح <http://127.0.0.1:5500>.

تأكد من تشغيل Backend أولًا. يمكن تغيير عنوان API في `frontend/src/js/config.js`.

> عند فتح الصفحة من هاتف آخر، لا تستخدم `localhost` باعتباره عنوان الكمبيوتر. استخدم عنوان IP المحلي للكمبيوتر في إعداد API، وافتح الصفحة ضمن شبكة موثوقة. الوصول إلى الكاميرا من جهاز آخر يتطلب عادةً HTTPS؛ `localhost` استثناء للمتصفح على نفس الجهاز.

## البيانات والنماذج

الصور الأصلية والبيانات المحلية والنماذج لا تُرفع إلى Git افتراضيًا. ضع صور التدريب في:

```text
data/raw/train/
```

في Windows PowerShell، يمكن استخراج ملف مجموعة التطوير الذي لديك مباشرةً إلى هذا المسار:

```powershell
Expand-Archive -Path .\dataset.zip -DestinationPath .\data\raw\train
```

ثم أنشئ جرد الصور:

```bash
python scripts/inspect_dataset.py --input data/raw/train --output data/interim/dataset_manifest.csv
```

سيسجل الملف أسماء الصور وأبعادها وحجمها، ويترك `product_id` و`product_name` فارغين لإكمالهما بعد تحديد هوية كل منتج. لا يقوم السكربت بتخمين هوية المنتجات.

دفتر البداية موجود في `notebooks/01_dataset_exploration.ipynb` ويمكن رفعه إلى Google Colab. انسخ بيانات التطوير إلى مساحة Colab أو Google Drive وفق احتياج التجربة، ولا تضع مجموعة الاختبار الخاصة في دفتر التدريب.

## واجهة التعرّف الحالية

المسار `POST /api/v1/recognition/predict` يستقبل إطارًا مؤقتًا من بث الكاميرا. حاليًا يعيد `503 model_not_ready` إلى أن نجهز النموذج ونربطه. هذه استجابة مقصودة وليست خطأً في الكاميرا.

## رفع المشروع إلى GitHub

بعد مراجعة `.gitignore` والتأكد من عدم وجود صور أو ملفات اختبار أو نماذج خاصة ضمن الملفات المتتبعة:

```bash
git init
git add .
git status
git commit -m "Initial Smart Cashier CV foundation"
git branch -M main
# أنشئ مستودعًا فارغًا في GitHub ثم أضف رابطه:
git remote add origin https://github.com/YOUR-USERNAME/smart-cashier-cv.git
git push -u origin main
```

استبدل `YOUR-USERNAME` برابط حسابك. لم أضع ملف License تلقائيًا؛ اختر الترخيص بعد تحديد ما إذا كان المستودع عامًا أو خاصًا وكيف تريد السماح بإعادة استخدام الكود.

## الاختبارات

```bash
pytest
```

## خارطة الطريق

- [x] إنشاء هيكل المستودع وفصل الواجهة عن API.
- [x] تشغيل الكاميرا وإرسال إطارات مؤقتة بمعدل محدود.
- [x] API أولي لإدارة المنتجات وتخزينها في SQLite.
- [x] أداة أولية لفحص الصور وإنشاء manifest.
- [ ] جرد الصور الحالية وربطها بمعرفات المنتجات.
- [ ] إنشاء Training / Validation split على مستوى جلسة التصوير أو المنتج وفق تصميم التجربة.
- [ ] مقارنة Classification وImage Embeddings على بيانات التطوير.
- [ ] تحديد معيار رفض المنتجات غير المسجلة (Unknown Detection).
- [ ] تصدير النموذج وربطه بخدمة التعرّف.
- [ ] اختبار Live Recognition على كاميرا حقيقية وقياس latency.
- [ ] إضافة السلة والفاتورة ومنع الإضافة المكررة من إطارات الفيديو.

## مبدأ مهم

لا تُستخدم مجموعة الاختبار الخاصة في اختيار النموذج أو ضبط الإعدادات. تبقى منفصلة حتى التقييم النهائي، ولا تُرفع إلى GitHub.
