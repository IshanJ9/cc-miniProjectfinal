# ⚡ Interview Buddy - Quick Start Guide

Get your AI-powered interview coach up and running in minutes!

## 📦 What You Get

```
✅ Complete frontend (Next.js + Material-UI)
✅ Complete backend (4 Python Lambda functions)
✅ Database schemas (DynamoDB)
✅ API endpoints configured
✅ Authentication ready (Cognito)
✅ Storage configured (S3)
✅ Environment variables provided
```

## 🚀 Start Here (5 Minutes)

### 1️⃣ Install Dependencies
```powershell
cd frontend
npm install
```

### 2️⃣ Verify Environment Variables
Check that `frontend/.env.local` contains:
```
NEXT_PUBLIC_USER_POOL_ID=us-east-1_RDf9BGMKw
NEXT_PUBLIC_USER_POOL_CLIENT_ID=3cfqoql9rnpc9ctq5rf20qu4l3
NEXT_PUBLIC_API_GATEWAY_URL=https://wm604c7994.execute-api.us-east-1.amazonaws.com/prod
NEXT_PUBLIC_RESUME_BUCKET=interview-buddy-resumes-516723929570
```

### 3️⃣ Start Development Server
```powershell
npm run dev
```

### 4️⃣ Open in Browser
```
http://localhost:3000
```

### 5️⃣ Test Authentication
- Click "Sign Up"
- Create new account
- Verify email (check spam folder)
- Sign in with your credentials

✨ **You're in!** 🎉

---

## 🛠️ AWS Backend Setup (30 Minutes)

Your environment variables are already configured, but you need to deploy the Lambda functions.

### Step 1: Package Lambda Functions
```powershell
# Resume Analyzer
cd backend\lambda\resume-analyzer
pip install -r requirements.txt -t .
Compress-Archive -Path * -DestinationPath resume-analyzer.zip -Force

# Question Generator
cd ..\question-generator
pip install -r requirements.txt -t .
Compress-Archive -Path * -DestinationPath question-generator.zip -Force

# Answer Evaluator
cd ..\answer-evaluator
pip install -r requirements.txt -t .
Compress-Archive -Path * -DestinationPath answer-evaluator.zip -Force

# Presigned URL Generator
cd ..\presigned-url-generator
pip install -r requirements.txt -t .
Compress-Archive -Path * -DestinationPath presigned-url-generator.zip -Force
```

### Step 2: Upload to AWS Lambda
1. Go to **AWS Console → Lambda → Create function**
2. For each function:
   - Name: ResumeAnalyzer / QuestionGenerator / AnswerEvaluator / PresignedUrlGenerator
   - Runtime: Python 3.11
   - Role: InterviewBuddyLambdaRole
   - Upload the corresponding .zip file
   - Add environment variables:
     - `GEMINI_API_KEY` = Your Gemini API Key
     - `RESUME_BUCKET` = interview-buddy-resumes-516723929570
   - Timeout: 30-60 seconds
   - Memory: 512 MB

### Step 3: Create API Gateway Endpoints
1. Go to **AWS Console → API Gateway → InterviewBuddyAPI**
2. For each resource create:
   - `/analyze-resume` → ResumeAnalyzer Lambda
   - `/generate-questions` → QuestionGenerator Lambda
   - `/evaluate-answer` → AnswerEvaluator Lambda
   - `/get-presigned-url` → PresignedUrlGenerator Lambda
3. Enable CORS on each resource
4. Deploy to "prod" stage

✅ **Backend is ready!**

---

## 🧪 Test the Application

### Test 1: Sign Up & Login
```
1. Visit http://localhost:3000
2. Click "Sign Up"
3. Create account
4. Verify email
5. Sign in
```

### Test 2: Resume Analysis
```
1. Go to Dashboard
2. Click "Analyze Resume"
3. Upload a resume (text format recommended)
4. Click "Upload & Analyze"
5. See results with scores and feedback
```

### Test 3: Practice Interview
```
1. Go to Dashboard
2. Click "Start Practice"
3. Enter: "Senior Software Engineer" (job title)
4. Enter: "Google" (company - optional)
5. Click "Generate Questions"
6. Answer the first question
7. Submit and see AI feedback
8. Continue through all questions
9. View overall score
```

---

## 📁 File Structure Overview

```
interview-buddy/
├── frontend/                          # Next.js app
│   ├── app/                           # Pages
│   │   ├── page.tsx                   # Login page (root)
│   │   ├── layout.tsx                 # Global layout
│   │   ├── dashboard/                 # Main dashboard
│   │   ├── resume-analysis/           # Resume upload & analysis
│   │   └── practice/                  # Interview practice
│   ├── lib/                           # Utilities
│   │   ├── amplify-config.ts          # AWS config
│   │   ├── api-client.ts              # API calls
│   │   └── s3-helper.ts               # S3 upload
│   ├── .env.local                     # Environment variables ⭐ UPDATE THESE
│   └── package.json                   # Dependencies
│
├── backend/                           # Lambda functions
│   └── lambda/
│       ├── resume-analyzer/           # Analyze resumes
│       ├── question-generator/        # Generate questions
│       ├── answer-evaluator/          # Evaluate answers
│       └── presigned-url-generator/   # S3 upload URLs
│
├── README.md                          # Project overview
├── DEPLOYMENT_GUIDE.md                # Complete deployment steps
├── QUICK_START.md                     # This file
└── AWS_SETUP.ps1                      # AWS setup script
```

---

## 🔧 Common Tasks

### Check if everything is working
```powershell
# Frontend
npm run build

# Check AWS Lambda logs
aws logs tail /aws/lambda/ResumeAnalyzer --follow
```

### Update Frontend
```powershell
npm run dev
```

### Redeploy Lambda Function
```powershell
# After making changes to lambda_function.py
cd backend\lambda\resume-analyzer
Compress-Archive -Path * -DestinationPath resume-analyzer.zip -Force
# Then upload to AWS Console
```

### Debug API Calls
1. Open browser DevTools (F12)
2. Go to Network tab
3. Try an action (upload resume, etc.)
4. See request/response details

---

## ⚠️ Troubleshooting

### "Cannot upload resume"
- Check API Gateway URL in `.env.local`
- Verify S3 bucket CORS is configured
- Check Lambda permissions

### "Cannot generate questions"
- Verify Lambda functions are deployed
- Check GEMINI_API_KEY is set
- Look at Lambda logs in CloudWatch

### "Cannot sign in"
- Check Cognito User Pool ID and Client ID
- Verify callback URL is http://localhost:3000/
- Ensure user is verified (check email)

### "Pages are blank or broken"
- Run `npm run build` to check for errors
- Open browser console (F12) for errors
- Check that `.env.local` has all variables

---

## 📚 Documentation

- **README.md** - Full project overview and architecture
- **DEPLOYMENT_GUIDE.md** - Detailed AWS setup and production deployment
- **AWS_SETUP.ps1** - Automated AWS setup script
- **Code Comments** - Inline documentation in source files

---

## 🎯 Next Steps

### Immediate
1. ✅ Install dependencies
2. ✅ Run frontend locally
3. ✅ Deploy Lambda functions
4. ✅ Test all features

### Short-term
- [ ] Add more interview questions
- [ ] Improve Gemini prompts
- [ ] Add performance analytics
- [ ] Implement interview history

### Long-term
- [ ] Mobile app (React Native)
- [ ] Video recording support
- [ ] Advanced analytics dashboard
- [ ] Company-specific question library
- [ ] Real-time collaboration

---

## 🆘 Need Help?

1. **Check the docs**: See DEPLOYMENT_GUIDE.md for detailed setup
2. **Check logs**: View Lambda logs in CloudWatch
3. **Check environment**: Verify `.env.local` variables
4. **Check AWS**: Ensure all services are configured correctly
5. **Read code comments**: Source files have detailed explanations

---

## ✨ What's Included

### Backend (AWS Lambda)
- ✅ Resume analyzer with Gemini AI
- ✅ Interview question generator
- ✅ Answer evaluator with scoring
- ✅ S3 upload URL generator

### Frontend (Next.js)
- ✅ Login/Sign up page
- ✅ Dashboard with options
- ✅ Resume upload & analysis
- ✅ Interview practice flow
- ✅ Real-time feedback display
- ✅ Score tracking

### Infrastructure (AWS)
- ✅ Lambda functions
- ✅ API Gateway
- ✅ DynamoDB tables
- ✅ S3 bucket
- ✅ Cognito setup
- ✅ IAM roles

---

## 🚀 You're All Set!

Your Interview Buddy application is ready to use. Start by:

1. **Developing locally**: `npm run dev`
2. **Testing features**: Create account → Upload resume → Practice interview
3. **Deploying**: Follow DEPLOYMENT_GUIDE.md for production

**Good luck! 🎉**

For questions or issues, check the troubleshooting section or review the detailed documentation in DEPLOYMENT_GUIDE.md.
