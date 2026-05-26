# 🚀 RK InfoTech LLC — Resume Design Dashboard
### Deployment Guide

---

## 📁 Project Structure
```
rk-resume-dashboard/
├── app.py                  # Flask main application
├── resume_processor.py     # PDF/DOCX/TXT parser
├── resume_tailor.py        # Resume tailoring + PDF/DOCX generator
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Frontend dashboard
├── static/
│   └── images/
│       └── logo.png        # RK InfoTech logo
├── uploads/                # Auto-created: user resume uploads
└── outputs/                # Auto-created: tailored resume downloads
```

---

## ⚙️ Requirements
- Python 3.8 or higher
- pip (Python package manager)

---

## 🖥️ LOCAL SETUP (Development)

### Step 1: Extract ZIP
```bash
unzip rk-resume-dashboard.zip
cd rk-resume-dashboard
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the App
```bash
python app.py
```

### Step 5: Open Browser
```
http://localhost:5000
```

---

## 🌐 DEPLOYMENT OPTIONS

### Option A: Deploy on Render.com (Free)
1. Push this project folder to a GitHub repo
2. Go to https://render.com → New → Web Service
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add `gunicorn` to requirements.txt
6. Click Deploy → Get your live URL!

### Option B: Deploy on Railway.app (Free Tier)
1. Go to https://railway.app
2. New Project → Deploy from GitHub
3. Link your repo
4. It auto-detects Python and deploys
5. Your URL: `https://your-app.railway.app`

### Option C: Deploy on VPS (DigitalOcean / AWS / Hostinger)

**Install on server:**
```bash
sudo apt update
sudo apt install python3 python3-pip nginx
cd /var/www/
git clone <your-repo> rk-resume-dashboard
cd rk-resume-dashboard
pip3 install -r requirements.txt
pip3 install gunicorn
```

**Run with Gunicorn:**
```bash
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

**Nginx Config (/etc/nginx/sites-available/rk-resume):**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    client_max_body_size 20M;
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/rk-resume /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**SSL (Free HTTPS with Certbot):**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Option D: Hostinger / cPanel Shared Hosting
1. Upload all files via File Manager
2. In cPanel → Python App → Create New App
3. Set Python version to 3.8+
4. Set App Root: path to your folder
5. Set App URL: your domain
6. Start Command: `app:app`
7. Install packages from requirements.txt

---

## 🔧 CONFIGURATION

Edit `app.py` to change:
- `MAX_CONTENT_LENGTH` — max file size (default 16MB)
- `port=5000` — change port if needed
- `debug=True` → `debug=False` in production

---

## 📦 Adding Gunicorn for Production
```bash
pip install gunicorn
# Add to requirements.txt: gunicorn>=21.0.0
```

**Start command:**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## ✅ How It Works

1. **Upload** your base resume (PDF/DOCX/TXT)
2. The system **parses** it — extracts name, contact, summary, experience, education, skills
3. **Enter** the Job Title and paste the Job Description
4. The system **analyzes** the JD — extracts keywords, required skills
5. It **tailors** your resume:
   - Updates the professional summary to mention the target role
   - Reorders skills to put JD-relevant ones first
   - Highlights matching keywords
   - Calculates ATS compatibility score
6. **Download** the tailored resume as PDF or DOCX

---

## 🛡️ No API Keys Needed
All processing is done **locally** using Python libraries:
- `pdfplumber` / `PyMuPDF` — PDF text extraction
- `python-docx` — DOCX parsing and generation
- `reportlab` — Professional PDF generation
- `Flask` — Web framework
- Custom NLP — keyword extraction & resume tailoring

---

Built with ❤️ by **RK InfoTech LLC** — *The Future Blooms in Code*
