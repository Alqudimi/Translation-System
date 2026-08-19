# دليل النشر الشامل - نظام الترجمة الإنجليزية-العربية

## مقدمة

هذا الدليل يوفر تعليمات مفصلة لنشر نظام الترجمة الإنجليزية-العربية عالي الأداء في بيئات الإنتاج المختلفة. سواء كنت تريد النشر على خادم محلي، خدمة سحابية، أو باستخدام حاويات Docker، ستجد هنا جميع المعلومات اللازمة لضمان نشر ناجح وآمن.

## متطلبات النشر

### متطلبات الأجهزة

#### للاستخدام الخفيف (أقل من 100 طلب/دقيقة)
- **المعالج**: 1 CPU Core (2.0 GHz أو أسرع)
- **الذاكرة**: 1 GB RAM
- **التخزين**: 2 GB مساحة فارغة (SSD مفضل)
- **الشبكة**: 10 Mbps اتصال إنترنت

#### للاستخدام المتوسط (100-1000 طلب/دقيقة)
- **المعالج**: 2 CPU Cores (2.4 GHz أو أسرع)
- **الذاكرة**: 4 GB RAM
- **التخزين**: 10 GB مساحة فارغة (SSD مطلوب)
- **الشبكة**: 50 Mbps اتصال إنترنت

#### للاستخدام الكثيف (أكثر من 1000 طلب/دقيقة)
- **المعالج**: 4+ CPU Cores (3.0 GHz أو أسرع)
- **الذاكرة**: 8+ GB RAM
- **التخزين**: 50+ GB مساحة فارغة (NVMe SSD مطلوب)
- **الشبكة**: 100+ Mbps اتصال إنترنت مستقر

### متطلبات البرمجيات

#### نظام التشغيل
- **Ubuntu**: 20.04 LTS أو أحدث (موصى به)
- **CentOS/RHEL**: 8 أو أحدث
- **Debian**: 10 أو أحدث
- **Windows Server**: 2019 أو أحدث (مع WSL2)

#### البرمجيات الأساسية
- **Python**: 3.8+ (Python 3.11 موصى به للأداء الأمثل)
- **pip**: أحدث إصدار
- **Git**: لاستنساخ المشروع
- **curl/wget**: لاختبار API

#### البرمجيات الاختيارية (للإنتاج)
- **Nginx**: كخادم ويب عكسي
- **Gunicorn**: كخادم WSGI للإنتاج
- **Docker**: للنشر باستخدام الحاويات
- **Redis**: للتخزين المؤقت المتقدم (اختياري)
- **PostgreSQL**: كبديل لـ SQLite في البيئات الكبيرة

## طرق النشر

### 1. النشر المباشر على الخادم

#### الخطوة 1: تحضير البيئة
```bash
# تحديث النظام
sudo apt update && sudo apt upgrade -y

# تثبيت Python والأدوات المطلوبة
sudo apt install python3 python3-pip python3-venv git curl -y

# إنشاء مستخدم للتطبيق (أمان إضافي)
sudo useradd -m -s /bin/bash translation-app
sudo usermod -aG sudo translation-app
```

#### الخطوة 2: استنساخ المشروع
```bash
# التبديل للمستخدم الجديد
sudo su - translation-app

# استنساخ المشروع
git clone https://github.com/Alqudimi/Translation-System.git
cd translation-system

# إنشاء البيئة الافتراضية
python3 -m venv venv
source venv/bin/activate

# تثبيت المتطلبات
pip install --upgrade pip
pip install -r requirements.txt
```

#### الخطوة 3: إعداد قاعدة البيانات
```bash
# إنشاء مجلد قاعدة البيانات
mkdir -p src/database

# إنشاء قاعدة البيانات
python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.create_all()
    print('تم إنشاء قاعدة البيانات بنجاح')
"

# استيراد بيانات عينة (اختياري)
python -c "
from src.utils.data_importer import DataImporter
DataImporter.create_sample_data('sample_data.json', 10000)
"

python -c "
import sys
sys.path.insert(0, '.')
from src.utils.data_importer import DataImporter
from src.main import app
with app.app_context():
    imported = DataImporter.import_from_json('sample_data.json')
    print(f'تم استيراد {imported} إدخال')
"
```

#### الخطوة 4: تثبيت Gunicorn للإنتاج
```bash
pip install gunicorn

# إنشاء ملف تكوين Gunicorn
cat > gunicorn.conf.py << EOF
bind = "0.0.0.0:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
user = "translation-app"
group = "translation-app"
tmp_upload_dir = None
errorlog = "/var/log/translation-system/error.log"
accesslog = "/var/log/translation-system/access.log"
loglevel = "info"
EOF

# إنشاء مجلد السجلات
sudo mkdir -p /var/log/translation-system
sudo chown translation-app:translation-app /var/log/translation-system
```

#### الخطوة 5: إنشاء خدمة systemd
```bash
# إنشاء ملف الخدمة
sudo tee /etc/systemd/system/translation-system.service > /dev/null << EOF
[Unit]
Description=Translation System API
After=network.target

[Service]
Type=notify
User=translation-app
Group=translation-app
RuntimeDirectory=translation-system
WorkingDirectory=/home/translation-app/translation-system
Environment=PATH=/home/translation-app/translation-system/venv/bin
ExecStart=/home/translation-app/translation-system/venv/bin/gunicorn -c gunicorn.conf.py src.main:app
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# تفعيل وتشغيل الخدمة
sudo systemctl daemon-reload
sudo systemctl enable translation-system
sudo systemctl start translation-system

# التحقق من حالة الخدمة
sudo systemctl status translation-system
```

#### الخطوة 6: إعداد Nginx كخادم عكسي
```bash
# تثبيت Nginx
sudo apt install nginx -y

# إنشاء تكوين الموقع
sudo tee /etc/nginx/sites-available/translation-system > /dev/null << EOF
server {
    listen 80;
    server_name your-domain.com;  # استبدل بنطاقك

    # إعدادات الأمان
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;

    # إعدادات الأداء
    client_max_body_size 100M;
    client_body_timeout 60s;
    client_header_timeout 60s;

    # تمرير الطلبات للتطبيق
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # إعدادات timeout
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # تمكين buffering للأداء
        proxy_buffering on;
        proxy_buffer_size 128k;
        proxy_buffers 4 256k;
        proxy_busy_buffers_size 256k;
    }

    # تحسين للملفات الثابتة
    location ~* \\.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # إعدادات السجلات
    access_log /var/log/nginx/translation-system.access.log;
    error_log /var/log/nginx/translation-system.error.log;
}
EOF

# تفعيل الموقع
sudo ln -s /etc/nginx/sites-available/translation-system /etc/nginx/sites-enabled/
sudo nginx -t  # اختبار التكوين
sudo systemctl restart nginx
```

### 2. النشر باستخدام Docker

#### الخطوة 1: إنشاء Dockerfile
```dockerfile
# إنشاء ملف Dockerfile
cat > Dockerfile << EOF
FROM python:3.11-slim

# تثبيت متطلبات النظام
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# إنشاء مستخدم غير root
RUN useradd --create-home --shell /bin/bash app

# تعيين مجلد العمل
WORKDIR /app

# نسخ ملف المتطلبات وتثبيتها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# نسخ الكود
COPY . .

# تغيير ملكية الملفات
RUN chown -R app:app /app

# التبديل للمستخدم غير root
USER app

# إنشاء قاعدة البيانات
RUN python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.create_all()
"

# تعريض المنفذ
EXPOSE 5000

# تشغيل التطبيق
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "src.main:app"]
EOF
```

#### الخطوة 2: إنشاء docker-compose.yml
```yaml
# إنشاء ملف docker-compose.yml
cat > docker-compose.yml << EOF
version: '3.8'

services:
  translation-api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
      # مفتاح الجلسة؛ يجب توليده مرة واحدة بأمان وعدم مشاركته أبداً:
      # python3 -c 'import secrets; print(secrets.token_hex(32))'
      - FLASK_SECRET_KEY=<generated-secure-secret-key>
      # وضع التصحيح يجب ألا يُفعَّل في الإنتاج أبداً (القيمة الافتراضية معطلة)
      - FLASK_DEBUG=0
      - DATABASE_URL=sqlite:///database/app.db
    volumes:
      - ./data:/app/src/database
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - translation-api
    restart: unless-stopped

volumes:
  data:
  logs:
EOF
```

#### الخطوة 3: إنشاء تكوين Nginx للـ Docker
```nginx
# إنشاء ملف nginx.conf
cat > nginx.conf << EOF
events {
    worker_connections 1024;
}

http {
    upstream translation_backend {
        server translation-api:5000;
    }

    server {
        listen 80;
        server_name localhost;

        location / {
            proxy_pass http://translation_backend;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }
    }
}
EOF
```

#### الخطوة 4: بناء وتشغيل الحاويات
```bash
# بناء الصورة
docker-compose build

# تشغيل الخدمات
docker-compose up -d

# التحقق من حالة الحاويات
docker-compose ps

# عرض السجلات
docker-compose logs -f translation-api
```

### 3. النشر على الخدمات السحابية

#### أ. النشر على AWS EC2

##### إعداد EC2 Instance
```bash
# إنشاء مثيل EC2 جديد
aws ec2 run-instances \\
    --image-id ami-0c02fb55956c7d316 \\
    --instance-type t3.medium \\
    --key-name your-key-pair \\
    --security-group-ids sg-xxxxxxxxx \\
    --subnet-id subnet-xxxxxxxxx \\
    --user-data file://user-data.sh

# محتوى ملف user-data.sh
cat > user-data.sh << EOF
#!/bin/bash
apt-get update
apt-get install -y python3 python3-pip git nginx
pip3 install gunicorn

# استنساخ المشروع
cd /opt
git clone https://github.com/your-username/translation-system.git
cd translation-system

# إعداد البيئة
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# إعداد قاعدة البيانات
python -c "
from src.main import app
from src.models.dictionary import db
with app.app_context():
    db.create_all()
"

# تشغيل التطبيق
gunicorn --bind 0.0.0.0:5000 --workers 4 --daemon src.main:app
EOF
```

##### إعداد Load Balancer
```bash
# إنشاء Application Load Balancer
aws elbv2 create-load-balancer \\
    --name translation-system-alb \\
    --subnets subnet-xxxxxxxxx subnet-yyyyyyyyy \\
    --security-groups sg-xxxxxxxxx

# إنشاء Target Group
aws elbv2 create-target-group \\
    --name translation-system-targets \\
    --protocol HTTP \\
    --port 5000 \\
    --vpc-id vpc-xxxxxxxxx \\
    --health-check-path /api/health
```

#### ب. النشر على Google Cloud Platform

##### إعداد Compute Engine
```bash
# إنشاء VM instance
gcloud compute instances create translation-system-vm \\
    --zone=us-central1-a \\
    --machine-type=e2-medium \\
    --image-family=ubuntu-2004-lts \\
    --image-project=ubuntu-os-cloud \\
    --boot-disk-size=20GB \\
    --tags=http-server,https-server

# الاتصال بالـ VM
gcloud compute ssh translation-system-vm --zone=us-central1-a
```

##### إعداد Cloud Load Balancing
```bash
# إنشاء instance group
gcloud compute instance-groups unmanaged create translation-system-group \\
    --zone=us-central1-a

# إضافة instances للمجموعة
gcloud compute instance-groups unmanaged add-instances translation-system-group \\
    --instances=translation-system-vm \\
    --zone=us-central1-a

# إنشاء health check
gcloud compute health-checks create http translation-system-health-check \\
    --port=5000 \\
    --request-path=/api/health

# إنشاء backend service
gcloud compute backend-services create translation-system-backend \\
    --protocol=HTTP \\
    --health-checks=translation-system-health-check \\
    --global
```

#### ج. النشر على Microsoft Azure

##### إعداد Virtual Machine
```bash
# إنشاء resource group
az group create --name translation-system-rg --location eastus

# إنشاء VM
az vm create \\
    --resource-group translation-system-rg \\
    --name translation-system-vm \\
    --image UbuntuLTS \\
    --admin-username azureuser \\
    --generate-ssh-keys \\
    --size Standard_B2s

# فتح المنافذ
az vm open-port --port 80 --resource-group translation-system-rg --name translation-system-vm
az vm open-port --port 5000 --resource-group translation-system-rg --name translation-system-vm
```

##### إعداد Application Gateway
```bash
# إنشاء virtual network
az network vnet create \\
    --resource-group translation-system-rg \\
    --name translation-system-vnet \\
    --address-prefix 10.0.0.0/16 \\
    --subnet-name translation-system-subnet \\
    --subnet-prefix 10.0.1.0/24

# إنشاء Application Gateway
az network application-gateway create \\
    --name translation-system-appgw \\
    --location eastus \\
    --resource-group translation-system-rg \\
    --vnet-name translation-system-vnet \\
    --subnet translation-system-subnet \\
    --capacity 2 \\
    --sku Standard_v2 \\
    --http-settings-cookie-based-affinity Disabled \\
    --frontend-port 80 \\
    --http-settings-port 5000 \\
    --http-settings-protocol Http
```

## إعدادات الأمان

### 1. تأمين قاعدة البيانات
```bash
# تشفير قاعدة البيانات (SQLite مع SQLCipher)
pip install pysqlcipher3

# إعداد كلمة مرور قاعدة البيانات
export DATABASE_PASSWORD="your-secure-password"

# تحديث تكوين قاعدة البيانات
cat >> src/config.py << EOF
import os
DATABASE_URL = f"sqlite+pysqlcipher://:{os.getenv('DATABASE_PASSWORD')}@/path/to/encrypted.db"
EOF
```

### 2. إعداد HTTPS/SSL
```bash
# الحصول على شهادة SSL مجانية من Let's Encrypt
sudo apt install certbot python3-certbot-nginx -y

# الحصول على الشهادة
sudo certbot --nginx -d your-domain.com

# تجديد تلقائي للشهادة
sudo crontab -e
# إضافة السطر التالي:
# 0 12 * * * /usr/bin/certbot renew --quiet
```

### 3. إعداد Firewall
```bash
# تفعيل UFW firewall
sudo ufw enable

# السماح بالمنافذ المطلوبة فقط
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS

# منع الوصول المباشر لمنفذ التطبيق
sudo ufw deny 5000/tcp

# عرض حالة الـ firewall
sudo ufw status verbose
```

### 4. إعداد Rate Limiting
```python
# تثبيت Flask-Limiter
pip install Flask-Limiter

# إضافة rate limiting للتطبيق
# في src/main.py
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["1000 per hour", "100 per minute"]
)

# تطبيق حدود مخصصة على endpoints حساسة
@app.route('/api/translate', methods=['POST'])
@limiter.limit("60 per minute")
def translate():
    # كود الترجمة
    pass
```

## المراقبة والصيانة

### 1. إعداد المراقبة
```bash
# تثبيت Prometheus و Grafana
# إنشاء ملف docker-compose للمراقبة
cat > monitoring-compose.yml << EOF
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana-storage:/var/lib/grafana

volumes:
  grafana-storage:
EOF

# تكوين Prometheus
cat > prometheus.yml << EOF
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'translation-system'
    static_configs:
      - targets: ['localhost:5000']
    metrics_path: '/api/metrics'
EOF
```

### 2. إعداد السجلات
```python
# إعداد logging متقدم
import logging
from logging.handlers import RotatingFileHandler
import os

if not os.path.exists('logs'):
    os.mkdir('logs')

file_handler = RotatingFileHandler(
    'logs/translation_system.log', 
    maxBytes=10240000, 
    backupCount=10
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
file_handler.setLevel(logging.INFO)
app.logger.addHandler(file_handler)
app.logger.setLevel(logging.INFO)
```

### 3. النسخ الاحتياطي التلقائي
```bash
# إنشاء سكريبت النسخ الاحتياطي
cat > backup.sh << EOF
#!/bin/bash

# إعدادات النسخ الاحتياطي
BACKUP_DIR="/backup/translation-system"
DB_PATH="/home/translation-app/translation-system/src/database/app.db"
DATE=$(date +%Y%m%d_%H%M%S)

# إنشاء مجلد النسخ الاحتياطي
mkdir -p \$BACKUP_DIR

# نسخ قاعدة البيانات
cp \$DB_PATH \$BACKUP_DIR/app_\$DATE.db

# ضغط النسخة الاحتياطية
gzip \$BACKUP_DIR/app_\$DATE.db

# حذف النسخ القديمة (أكثر من 30 يوم)
find \$BACKUP_DIR -name "*.gz" -mtime +30 -delete

# رفع النسخة الاحتياطية للسحابة (اختياري)
# aws s3 cp \$BACKUP_DIR/app_\$DATE.db.gz s3://your-backup-bucket/

echo "تم إنشاء نسخة احتياطية: app_\$DATE.db.gz"
EOF

chmod +x backup.sh

# إضافة مهمة cron للنسخ الاحتياطي اليومي
crontab -e
# إضافة السطر التالي:
# 0 2 * * * /path/to/backup.sh
```

## اختبار النشر

### 1. اختبارات الوظائف الأساسية
```bash
# اختبار صحة النظام
curl -f http://your-domain.com/api/health

# اختبار الترجمة
curl -X POST http://your-domain.com/api/translate \\
  -H "Content-Type: application/json" \\
  -d '{"text": "hello world"}'

# اختبار البحث
curl http://your-domain.com/api/dictionary/hello
```

### 2. اختبارات الأداء
```bash
# تثبيت أدوات اختبار الأداء
sudo apt install apache2-utils -y

# اختبار التحميل الأساسي
ab -n 1000 -c 10 http://your-domain.com/api/health

# اختبار التحميل للترجمة
ab -n 100 -c 5 -p post_data.json -T application/json \\
   http://your-domain.com/api/translate

# محتوى ملف post_data.json
echo '{"text": "hello"}' > post_data.json
```

### 3. اختبارات الأمان
```bash
# فحص المنافذ المفتوحة
nmap -sS your-domain.com

# اختبار SSL
sslscan your-domain.com

# فحص headers الأمان
curl -I http://your-domain.com/api/health
```

## استكشاف الأخطاء

### مشاكل شائعة وحلولها

#### 1. خطأ "Connection refused"
```bash
# التحقق من تشغيل الخدمة
sudo systemctl status translation-system

# التحقق من المنافذ
sudo netstat -tlnp | grep :5000

# فحص السجلات
sudo journalctl -u translation-system -f
```

#### 2. بطء في الأداء
```bash
# مراقبة استخدام الموارد
htop
iotop

# فحص استعلامات قاعدة البيانات
sqlite3 src/database/app.db ".schema"
sqlite3 src/database/app.db "EXPLAIN QUERY PLAN SELECT * FROM dictionary_entries WHERE english_word = 'hello';"

# تحسين قاعدة البيانات
sqlite3 src/database/app.db "VACUUM; ANALYZE;"
```

#### 3. مشاكل الذاكرة
```bash
# مراقبة استخدام الذاكرة
free -h
ps aux --sort=-%mem | head

# تقليل استخدام الذاكرة
# تعديل إعدادات Gunicorn
# تقليل حجم التخزين المؤقت
```

#### 4. مشاكل SSL/HTTPS
```bash
# التحقق من صحة الشهادة
openssl s_client -connect your-domain.com:443

# تجديد شهادة Let's Encrypt
sudo certbot renew --dry-run

# فحص تكوين Nginx
sudo nginx -t
```

## الصيانة الدورية

### مهام يومية
- مراقبة السجلات للأخطاء
- التحقق من استخدام الموارد
- فحص النسخ الاحتياطية

### مهام أسبوعية
- تحديث النظام والحزم
- تنظيف السجلات القديمة
- مراجعة إحصائيات الأداء

### مهام شهرية
- تحسين قاعدة البيانات
- مراجعة إعدادات الأمان
- اختبار استعادة النسخ الاحتياطية

## الخلاصة

هذا الدليل يوفر إرشادات شاملة لنشر نظام الترجمة في بيئات مختلفة. اختر الطريقة التي تناسب احتياجاتك وتأكد من اتباع أفضل الممارسات للأمان والأداء. لا تتردد في الرجوع إلى هذا الدليل عند الحاجة لاستكشاف الأخطاء أو إجراء صيانة دورية للنظام.

