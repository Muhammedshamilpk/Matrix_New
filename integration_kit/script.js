console.log("MatrixLead Website Integration Loaded");

// Smooth scrolling
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// CHANGE THIS TO YOUR PRODUCTION BACKEND URL
// For local testing: "http://127.0.0.1:8000"
// For deployment: "https://your-backend.ngrok-free.app" (or similar)
const API_BASE_URL = "http://127.0.0.1:8000";

// Handle Form Submission (Frontend -> Backend Integration)
const leadForm = document.getElementById('leadForm');
if (leadForm) {
    leadForm.addEventListener('submit', async function (e) {
        e.preventDefault();

        // 1. Basic Validation
        const terms = document.getElementById("terms");
        if (terms && !terms.checked) {
            alert("Please accept the Terms and Conditions.");
            return;
        }

        const notRobot = document.getElementById("not-robot");
        if (notRobot && !notRobot.checked) {
            alert("Please confirm you are not a robot.");
            return;
        }

        const submitBtn = leadForm.querySelector('.submit-btn');
        const originalBtnText = submitBtn.innerText;

        submitBtn.innerText = "SENDING...";
        submitBtn.disabled = true;

        // 2. Gather Data from Form
        const formData = new FormData(leadForm);
        const data = Object.fromEntries(formData.entries());

        // Construct Payload matching the updated LeadCreate schema in Backend
        const payload = {
            full_name: data.name,
            work_email: data.email,
            phone_whatsapp: data.phone,
            city: data.city,
            company_name: data.company,
            company_website: data.website,
            company_size: data.company_size,
            user_role: data.job_title,
            is_decision_maker: data.is_decision_maker,
            intent_requirement: data.intent,
            requirement_description: data.message,
            budget_range: data.budget,
            implementation_timeline: data.timeline
        };

        try {
            console.log("Sending payload:", payload);

            // 3. Send to API
            const response = await fetch(`${API_BASE_URL}/api/leads`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                const result = await response.json();
                console.log("Success:", result);
                alert("Thank you! Your message has been sent. We will contact you shortly.");
                leadForm.reset();
            } else {
                const errorData = await response.json();
                console.error("Server Error:", errorData);
                // Extract detail if available for better debugging
                const errorMsg = errorData.detail ? JSON.stringify(errorData.detail) : "Unknown error";
                alert(`Failed to send message: ${errorMsg}`);
            }

        } catch (error) {
            console.error("Network Error:", error);
            alert("Could not connect to the server. Please ensure the backend (start_backend.bat) is running.");
        } finally {
            submitBtn.innerText = originalBtnText;
            submitBtn.disabled = false;
        }
    });
}
