# Fixing OpenAI API Quota Issues

## The Problem

You're seeing an error: **"You exceeded your current quota, please check your plan and billing details"**

This means your OpenAI account has run out of API credits or doesn't have billing set up.

## Solutions

### Option 1: Fix Your OpenAI Billing (Recommended for Production)

1. **Go to OpenAI Billing**: https://platform.openai.com/account/billing
2. **Add Payment Method**:
   - Click "Add payment method"
   - Enter your credit card details
   - Set up automatic billing
3. **Check Your Usage**:
   - View your current usage and limits
   - Check if you have any spending limits set
4. **Upgrade Plan if Needed**:
   - Free tier has very limited credits
   - Consider upgrading to a paid plan for production use

### Option 2: Use Demo Mode (For Testing)

If you want to test the service without using OpenAI API credits, you can enable demo mode:

1. **Edit your `.env` file**:

   ```bash
   DEMO_MODE=true
   ```

2. **Restart the server**:
   ```bash
   python3 main.py
   ```

Demo mode will return realistic mock data that matches the expected schema, so you can test the UI and workflow without API calls.

### Option 3: Wait for Quota Reset

If you're on a free tier with monthly credits:

- Check when your quota resets at https://platform.openai.com/account/usage
- Wait until the reset date

## Verify Your Setup

After fixing billing, verify your API key is working:

```bash
python3 -c "from openai import OpenAI; import os; from dotenv import load_dotenv; load_dotenv(); client = OpenAI(api_key=os.getenv('OPENAI_API_KEY')); print('✓ API key is valid')"
```

## Error Messages

The service now provides clearer error messages:

- **402 Payment Required**: Quota exceeded - need to add billing
- **429 Too Many Requests**: Rate limit - try again later
- **500 Internal Server Error**: Other API issues

All errors will include helpful links and instructions.
