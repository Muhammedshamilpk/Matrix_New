
# MatrixLead Integration Kit

This kit allows you to connect any external website or landing page to your MatrixLead B2B Engine.
When a user fills a form on your website, their data is instantly sent to MatrixLead for AI Scoring and Qualification.

## **How it Works**
1.  **Frontend Script:** You add a small JavaScript snippet to your website's form.
2.  **Data Transmission:** The script sends the form data to your MatrixLead API.
3.  **AI Engine:** MatrixLead qualifies the lead, calculates a score, and assigns a status (Hot, Warm, etc.).
4.  **Dashboard:** The lead appears in your dashboard instantly.

## **Installation for Developers**

### **Option 1: Universal JavaScript Loader (Recommended)**
Copy this code and paste it just before the closing `</body>` tag of your website.
Replace `YOUR_API_URL` with your MatrixLead Server URL (e.g., `https://api.matrixlead.com` or `http://localhost:8000`).

```html
<script>
  (function(w, d, url) {
    w.MatrixLead = {
      submit: async function(formId, sourceName) {
        const form = d.getElementById(formId);
        if (!form) return console.error("MatrixLead: Form not found!");
        
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        
        // Add Source
        data.source = sourceName || window.location.hostname;
        
        try {
          const response = await fetch(`${url}/api/leads`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
          });
          const result = await response.json();
          console.log("MatrixLead Success:", result);
          alert("Thank you! Our AI agent will contact you shortly.");
        } catch (err) {
          console.error("MatrixLead Error:", err);
        }
      }
    };
  })(window, document, "http://localhost:8000"); // <--- REPLACE THIS URL
</script>
```

**Usage:**
Add `onsubmit` to your form tag:
```html
<form id="contactForm" onsubmit="event.preventDefault(); MatrixLead.submit('contactForm', 'Landing Page');">
  <input name="name" required placeholder="Name">
  <input name="email" required placeholder="Email">
  <input name="phone" required placeholder="Phone">
  <input name="company" placeholder="Company Name">
  <button type="submit">Get Started</button>
</form>
```

---

### **Option 2: React / Next.js Hook**
If you are building a B2B SaaS in React/Next.js, copy `useMatrixLead.js` from this folder into your project.

```javascript
/* useMatrixLead.js */
import { useState } from 'react';

export const useMatrixLead = (apiUrl = "http://localhost:8000") => {
  const [loading, setLoading] = useState(false);

  const submitLead = async (leadData) => {
    setLoading(true);
    try {
      const res = await fetch(`${apiUrl}/api/leads`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(leadData),
      });
      const data = await res.json();
      setLoading(false);
      return { success: true, data };
    } catch (error) {
      setLoading(false);
      return { success: false, error };
    }
  };

  return { submitLead, loading };
};
```

**Usage in Component:**
```javascript
import { useMatrixLead } from './hooks/useMatrixLead';

export default function ContactForm() {
  const { submitLead, loading } = useMatrixLead();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await submitLead({
      name: "Jane Doe",
      email: "jane@company.com",
      phone: "555-0199",
      company: "Tech Corp",
      source: "React App"
    });
    
    if (result.success) alert("Lead Qualified!");
  };

  return <button onClick={handleSubmit} disabled={loading}>Submit</button>;
}
```

---

## **API Reference**
**POST** `/api/leads`

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | Yes | Full Name of the lead |
| `email` | string | Yes | Business Email |
| `phone` | string | Yes | Contact Number |
| `company` | string | No | Company Name |
| `website` | string | No | Company Website URL |
| `role` | string | No | Job Title |
| `size` | string | No | Employee Count (e.g. "10-50") |
| `budget` | string | No | Estimated Budget |

Success Response:
```json
{
  "id": 105,
  "status": "QUALIFIED",
  "score": 0.85,
  "enriched": true
}
```
