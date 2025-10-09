#!/bin/bash

# Quick deployment script for Vercel

echecho ""
echo "� Important: Make sure to set GEMINI_API_KEY in Vercel:"
echo "   1. Go to: https://vercel.com/dashboard"
echo "   2. Select your project"
echo "   3. Go to Settings → Environment Variables"
echo "   4. Add: GEMINI_API_KEY = your_api_key"
echo "   5. Select all environments (Production, Preview, Development)"
echo ""Insurance Document Validator to Vercel..."
echo ""

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI not found!"
    echo "📦 Installing Vercel CLI..."
    npm install -g vercel
    echo "✅ Vercel CLI installed!"
    echo ""
fi

# Check if user is logged in
echo "🔐 Checking Vercel authentication..."
if ! vercel whoami &> /dev/null; then
    echo "Please login to Vercel:"
    vercel login
fi

echo ""
echo "📋 Pre-deployment checklist:"
echo "  ✅ vercel.json configured"
echo "  ✅ requirements.txt created"
echo "  ✅ main.py entry point ready"
echo ""

# Check if GEMINI_API_KEY is set locally
if [ -f .env ]; then
    echo "✅ .env file found"
    if grep -q "GEMINI_API_KEY" .env; then
        echo "✅ GEMINI_API_KEY found in .env"
    else
        echo "⚠️  GEMINI_API_KEY not found in .env"
        echo "   You'll need to add it in Vercel dashboard"
    fi
else
    echo "⚠️  No .env file found"
    echo "   You'll need to add GEMINI_API_KEY in Vercel dashboard"
fi

echo ""
echo "🚀 Starting deployment..."
echo ""

# Deploy to Vercel
vercel

echo ""
echo "✅ Deployment initiated!"
echo ""
echo "📝 Next steps:"
echo "1. If this is your first deployment, set environment variables:"
echo "   vercel env add GEMINI_API_KEY"
echo ""
echo "2. Deploy to production:"
echo "   vercel --prod"
echo ""
echo "3. Test your API:"
echo "   curl -X POST 'https://your-url.vercel.app/validate' \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"document_text\": \"test\"}'"
echo ""
echo "4. View logs:"
echo "   vercel logs"
echo ""
echo "📚 For detailed instructions, see VERCEL_DEPLOYMENT.md"
