
(function (window, document) {
    // Current valid API Endpoint (Auto-configured for local dev)
    const DEFAULT_API_URL = "http://localhost:8000";

    class MatrixLeadSDK {
        constructor(config = {}) {
            this.apiUrl = config.apiUrl || DEFAULT_API_URL;
            this.apiKey = config.apiKey || ""; // Reserved for future use
        }

        async submitForm(formId, source = "Website") {
            const form = document.getElementById(formId);
            if (!form) {
                console.error(`[MatrixLead] Form #${formId} not found.`);
                return;
            }

            // Convert Form Data to JSON
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            // Standardize Keys (Simple Mapping)
            // If your form has different names, this ensures basics are captured
            if (!data.name && data["full-name"]) data.name = data["full-name"];
            if (!data.email && data["email-address"]) data.email = data["email-address"];

            // Attach Metadata
            data.source = source;
            data.data = {
                metadata: {
                    userAgent: navigator.userAgent,
                    referrer: document.referrer,
                    timestamp: new Date().toISOString()
                }
            };

            // Basic Validation
            if (!data.name || !data.email || !data.phone) {
                console.warn("[MatrixLead] Missing required fields: Name, Email, or Phone.");
                alert("Please fill in Name, Email, and Phone.");
                return;
            }

            try {
                const response = await fetch(`${this.apiUrl}/api/leads`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                });

                if (!response.ok) {
                    throw new Error(`API Error: ${response.statusText}`);
                }

                const result = await response.json();
                console.log("[MatrixLead] Lead Submitted Successfully:", result);

                // Optional: Dispatch Event for UI handling
                const event = new CustomEvent('matrix-lead-success', { detail: result });
                document.dispatchEvent(event);

                return result;

            } catch (error) {
                console.error("[MatrixLead] Submission Failed:", error);
                alert("We encountered an error submitting your details. Please try again.");
            }
        }
    }

    // Expose to Window
    window.MatrixLead = new MatrixLeadSDK();

})(window, document);
