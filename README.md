# MatrixLead.ai

**AI-Powered Lead Qualification & Automated Sales Engagement System**

MatrixLead.ai is an intelligent lead management system that automatically qualifies leads using multi-factor analysis and sends personalized emails to qualified prospects.

## 🚀 Recent Improvements (December 2025)

### ✅ Enhanced Lead Qualification
- **Multi-factor scoring** with 10+ dimensions (industry, company size, buying intent, urgency)
- **6 qualification tiers** (HOT, QUALIFIED, WARM, NURTURE, REVIEW, NOT_QUALIFIED)
- **Intelligent risk assessment** with differentiated penalties
- **Combination bonuses** for high-quality signal patterns

### ✅ Automatic Email Sending
- **Real SMTP integration** (Gmail, Outlook, SendGrid, Amazon SES)
- **Professional HTML templates** with personalized content
- **Automatic sending** for HOT, QUALIFIED, and WARM leads
- **Tier-based customization** (urgency, messaging, call-to-action)

**📖 See [IMPROVEMENTS_SUMMARY.md](IMPROVEMENTS_SUMMARY.md) for quick overview**  
**📚 See [IMPROVEMENTS.md](IMPROVEMENTS.md) for detailed documentation**

## 🎯 Features

- **Multi-Tool Lead Analysis**: Email validation, phone verification, company enrichment, intent detection
- **AI-Powered Scoring**: Weighted scoring with industry and intent bonuses
- **Dual-Channel Automation**: 
  - **Email Outreach** - Personalized emails via SMTP
  - **WhatsApp Messages** - Automated WhatsApp via Meta Cloud API (FREE)
- **Risk Detection**: Identifies disposable emails, fake companies, spam patterns
- **Confidence Scoring**: Measures data quality and completeness
- **Dashboard UI**: Modern interface for lead management

## 🏗️ Architecture

```
Frontend (React) → Backend (FastAPI) → Agents (Qualification) → MCP Tools
                                              ↓
                                    ┌─────────┴─────────┐
                                    ↓                   ↓
                              Email Service      WhatsApp Service
                                (SMTP)           (Meta Cloud API)
                                                    FREE!
```

## 🚀 Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url>
cd MatrixNew
```

### 2. Configure Email Service
```bash
python setup_email.py
# Follow the interactive prompts
```

### 3. Configure WhatsApp (Optional but Recommended)
```bash
python setup_whatsapp.py
# Follow the interactive prompts
```

### 4. Start Services
```bash
docker-compose up -d
```

### 5. Test the System
```bash
python test_flow.py
```

## 📊 Qualification Tiers

| Tier | Score | Action | Email Sent | WhatsApp Sent |
|------|-------|--------|------------|---------------|
| 🔥 **HOT** | ≥88% | Immediate contact | ✅ Yes | ✅ Yes |
| ⭐ **QUALIFIED** | ≥75% | Contact within 24h | ✅ Yes | ✅ Yes |
| 🌡️ **WARM** | ≥65% | Contact within 48h | ✅ Yes | ✅ Yes |
| 🌱 **NURTURE** | ≥50% | Drip campaign | ❌ No | ❌ No |
| 👁️ **REVIEW** | ≥35% | Manual review | ❌ No | ❌ No |
| ❌ **NOT_QUALIFIED** | <35% | Reject | ❌ No | ❌ No |

## 📁 Project Structure

```
MatrixNew/
├── frontend/          # React dashboard
├── backend/           # FastAPI backend
│   └── app/
│       ├── api/       # API routes
│       ├── models/    # Database models
│       └── crud/      # Database operations
├── agents/            # Lead qualification agents
│   ├── agent_runner.py      # Main agent orchestrator
│   ├── sales_agent.py       # Email sending agent
│   ├── email_service.py     # SMTP email service
│   ├── whatsapp_service.py  # WhatsApp automation service
│   └── whatsapp_bulk_sender.py # Bulk messaging tool
├── mcp/               # MCP tools (microservices)
├── setup_whatsapp.py  # WhatsApp setup script
└── test_flow.py       # End-to-end test script
```

## 🔧 Configuration

### WhatsApp Service Setup (FREE)

1. **Meta Cloud API** (Recommended - 1,000 FREE messages/month):
   - Create Meta Developer account: https://developers.facebook.com/
   - Create app and add WhatsApp product
   - Get Phone Number ID and Access Token
   - Run: `python setup_whatsapp.py`

See `agents/.env.example` for configuration templates.

## 📈 Usage

### Create a Lead
```bash
curl -X POST http://localhost:8000/api/leads \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@techcorp.com",
    "company": "TechCorp",
    "phone": "+1234567890",
    "data": {"message": "Interested in AI solutions"}
  }'
```

### View Leads
```bash
curl http://localhost:8000/api/leads
```

### Dashboard
Open http://localhost:3005 in your browser

## 🧪 Testing

```bash
# Run end-to-end test
python test_flow.py

# Check logs
docker-compose logs -f agents
docker-compose logs -f backend
```

## 📊 Monitoring

### Database Logs
```sql
-- View qualification results
SELECT * FROM logs WHERE event_type = 'agent_result';

-- View email sending status
SELECT * FROM logs WHERE event_type IN ('email_sent', 'email_failed');

-- View qualified leads
SELECT * FROM leads WHERE status IN ('HOT', 'QUALIFIED', 'WARM');
```

## 🎨 Customization

### Adjust Qualification Thresholds
Edit `mcp/aggregator/main.py` - `calculate_score()` function

### Customize Email Templates
Edit `agents/email_service.py` - `generate_qualified_lead_email()` function

### Add High-Value Industries
Edit `mcp/aggregator/main.py` - `HIGH_VALUE_INDUSTRIES` set

## 🔒 Security

- Never commit `.env` files
- Use App Passwords for Gmail (not regular passwords)
- Consider dedicated email service for production
- Implement rate limiting
- Add unsubscribe functionality for compliance

## 📚 Documentation

- **[IMPROVEMENTS_SUMMARY.md](IMPROVEMENTS_SUMMARY.md)** - Quick overview of recent improvements
- **[IMPROVEMENTS.md](IMPROVEMENTS.md)** - Detailed documentation with examples
- **[agents/.env.example](agents/.env.example)** - Email configuration template

## 🛠️ Tech Stack

- **Frontend**: React, TailwindCSS
- **Backend**: FastAPI, SQLAlchemy, SQLite
- **Agents**: Python, httpx, asyncio
- **MCP Tools**: FastAPI microservices
- **AI/LLM**: Groq (Llama 3.1)
- **Email**: SMTP (Gmail, SendGrid, SES, etc.)


<img width="1644" height="808" alt="Screenshot 2026-01-10 141129" src="https://github.com/user-attachments/assets/a73281c6-8795-4d06-ad56-c1b24c88e3b6" />

<img width="1886" height="907" alt="Screenshot 2026-01-07 171000" src="https://github.com/user-attachments/assets/fcf03bef-26ec-4b12-a4d0-54af61349e21" />



## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

[Your License Here]

## 🆘 Support

For issues or questions:
1. Check [IMPROVEMENTS.md](IMPROVEMENTS.md) for troubleshooting
2. Review logs: `docker-compose logs`
3. Open an issue on GitHub

---

**Built with ❤️ using AI-powered automation**
