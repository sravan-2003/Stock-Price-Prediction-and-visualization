# Deployment Guide

## Quick Deploy Options

### Option 1: Railway (Recommended)
1. Go to [Railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will automatically detect the Python app and deploy it
6. Your app will be available at `https://your-app-name.railway.app`

### Option 2: Render
1. Go to [Render.com](https://render.com)
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your GitHub repository
5. Use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Python Version: 3.9
6. Click "Create Web Service"

### Option 3: Heroku
1. Install Heroku CLI
2. Run these commands:
```bash
heroku create your-app-name
git add .
git commit -m "Initial commit"
git push heroku main
```

## Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open http://localhost:5000 in your browser

## Environment Variables

For production deployment, set these environment variables:
- `SECRET_KEY`: A secure secret key for Flask sessions
- `DATABASE_URL`: Database connection string (if using external database)

## Features Included

✅ Real-time stock data fetching (NSE + Global)  
✅ Technical indicators (SMA, RSI, MACD, Bollinger Bands)  
✅ BUY/SELL/HOLD signals with confidence scores  
✅ Interactive charts and visualizations  
✅ Single stock analysis  
✅ Multiple stock comparison with ranking  
✅ Search suggestions  
✅ User authentication (signup/login)  
✅ Portfolio tracking with P&L calculations  
✅ Favorite stocks management  
✅ Responsive design  

## API Endpoints

- `GET /` - Home page
- `GET /login` - Login page
- `GET /signup` - Signup page
- `GET /dashboard` - User dashboard (requires login)
- `GET /api/search?q=query` - Search stocks
- `GET /api/analyze/<symbol>` - Analyze single stock
- `GET /api/compare?symbols=sym1,sym2` - Compare stocks
- `GET /api/portfolio` - Get user portfolio
- `POST /api/portfolio` - Add to portfolio
- `GET /api/favorites` - Get favorites
- `POST /api/favorites` - Add to favorites

## Troubleshooting

If you encounter issues:

1. **Import errors**: Make sure all dependencies are installed
2. **Database errors**: The app uses SQLite by default, which should work out of the box
3. **Stock data errors**: Some stocks might not be available, try different symbols
4. **Deployment issues**: Check the logs in your hosting platform

## Support

For issues or questions, please check the application logs or contact support.

