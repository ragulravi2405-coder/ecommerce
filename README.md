# ShopNest — Full Stack Ecommerce App

Built with **Flask + MongoDB + HTML/CSS/JS**. Zero external CSS frameworks.

## Features
- User Registration & Login (hashed passwords)
- Product listing with search & category filter
- Add to cart (session-based)
- Admin Panel (separate login at `/admin/login`)
  - Add / Edit / Delete products
  - View registered users

---

## Local Development

```bash
# 1. Create virtual env
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set env vars (or create a .env file)
export MONGO_URI="mongodb://localhost:27017/ecommerce_db"
export SECRET_KEY="your-secret-key-here"

# 4. Run
python app.py
```

Open http://localhost:5000

### Create Admin Account
Visit: http://localhost:5000/setup-admin  
Credentials: `admin@shop.com` / `admin123`  
**Change these immediately in production!**

---

## Deploy to Render

### Step 1 — MongoDB Atlas (free)
1. Go to https://cloud.mongodb.com and create a free cluster
2. Create a database user with password
3. Whitelist `0.0.0.0/0` in Network Access
4. Copy the connection string: `mongodb+srv://user:pass@cluster.mongodb.net/ecommerce_db`

### Step 2 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/shopnest.git
git push -u origin main
```

### Step 3 — Deploy on Render
1. Go to https://render.com → New → Web Service
2. Connect your GitHub repo
3. Set these environment variables in Render dashboard:
   - `MONGO_URI` = your Atlas connection string
   - `SECRET_KEY` = any random long string
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `gunicorn app:app`
6. Click **Deploy**

### Step 4 — Create Admin
Visit `https://your-app.onrender.com/setup-admin` once deployed.

---

## URL Reference

| Route | Description |
|-------|-------------|
| `/` | Shop homepage |
| `/login` | User login |
| `/register` | User registration |
| `/cart` | Shopping cart |
| `/admin/login` | Admin login |
| `/admin` | Admin dashboard |
| `/admin/product/add` | Add product |
| `/admin/product/edit/<id>` | Edit product |
| `/setup-admin` | Create first admin (run once) |
