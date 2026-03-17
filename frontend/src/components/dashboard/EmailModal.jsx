import { motion, AnimatePresence } from "framer-motion";
import { X, Mail, CheckCircle, AlertTriangle, Shield, TrendingUp, Target, CheckCircle2 } from "lucide-react";

export default function EmailModal({ lead, onClose }) {
    if (!lead) return null;

    const getStatusVariant = (status) => {
        switch (status) {
            case 'HOT': return { color: "text-red-400", bg: "bg-red-500/10", border: "border-red-500/20" };
            case 'QUALIFIED': return { color: "text-green-400", bg: "bg-green-500/10", border: "border-green-500/20" };
            case 'WARM': return { color: "text-yellow-400", bg: "bg-yellow-500/10", border: "border-yellow-500/20" };
            default: return { color: "text-blue-400", bg: "bg-blue-500/10", border: "border-blue-500/20" };
        }
    };

    const status = getStatusVariant(lead.status);

    // Email Generation Logic
    const getEmailPreview = () => {
        const isQualified = ["HOT", "QUALIFIED"].includes(lead.status);
        const companyName = lead.company || "your company";
        const name = lead.name || "there";
        const telegramLink = "https://t.me/MatrixLead_2026_Bot";

        let subject = "";
        let body = "";

        if (isQualified) {
            if (lead.status === "HOT") subject = `Exclusive Opportunity for ${companyName}`;
            else subject = `Great fit for ${companyName} - Let's connect`;

            body = `Hi ${name},\n\nThank you for taking the time to share your details with us.\nWe’ve reviewed your information and your requirements look like a great fit 👍\n\nTo move forward quickly and give you instant updates, we’ve set up a dedicated Telegram assistant where you can:\n\n• Get faster responses\n• Share additional details\n• Receive updates and next steps instantly\n\n👉 **Join our Telegram Bot here:**\n${telegramLink}\n\nOnce you join, our system will guide you automatically.\n\nLooking forward to connecting with you.\n\nBest regards,\nThe MatrixLead Team`;
        } else {
            subject = "Regarding your application with MatrixLead";
            body = `Hi ${name},\n\nThank you for reaching out and sharing your details with us.\n\nAfter reviewing the information provided, we feel that your current requirements may not be the right fit for our services at this time. Because of this, we won’t be able to move forward right now.\n\nThat said, we truly appreciate your interest, and you’re welcome to reach out again in the future if your needs change.\n\nIf you have any further questions or would like general information, feel free to say "Hi" to our assistant here:\n\n👉 ${telegramLink}\n\nWishing you all the best.\n\nKind regards,\nThe MatrixLead Team`;
        }
        return { subject, body };
    };

    const emailContent = getEmailPreview();

    return (
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 bg-black/60 backdrop-blur-sm flex justify-end z-50"
                onClick={onClose}
            >
                <motion.div
                    initial={{ x: "100%", opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    exit={{ x: "100%", opacity: 0 }}
                    transition={{ type: "spring", damping: 25, stiffness: 200 }}
                    className="bg-zinc-950 border-l border-white/10 w-full max-w-xl h-full shadow-2xl flex flex-col relative"
                    onClick={(e) => e.stopPropagation()}
                >
                    {/* Email Header */}
                    <div className="p-6 border-b border-white/5 bg-zinc-900/50 shrink-0 flex items-center justify-between">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-zinc-900 rounded-xl border border-white/5">
                                <Mail className="w-6 h-6 text-purple-400" />
                            </div>
                            <div>
                                <h2 className="text-xl font-bold text-white">Email Preview</h2>
                                <div className="flex items-center gap-2 mt-0.5">
                                    <p className="text-sm text-gray-500">for {lead.name}</p>
                                    <span className={`text-[10px] px-2 py-0.5 rounded border ${status.color} ${status.border} ${status.bg} font-bold`}>
                                        {lead.status}
                                    </span>
                                </div>
                            </div>
                        </div>
                        <button
                            onClick={onClose}
                            className="p-2 rounded-full hover:bg-white/10 transition-colors text-gray-400 hover:text-white"
                        >
                            <X className="w-6 h-6" />
                        </button>
                    </div>

                    {/* Email Content */}
                    <div className="flex-1 overflow-y-auto custom-scrollbar p-8 space-y-6">
                        <div className="bg-zinc-900 border border-white/10 rounded-2xl p-6">
                            <div className="flex items-center gap-2 mb-4">
                                <Mail className="w-5 h-5 text-gray-400" />
                                <span className="text-xs font-bold uppercase tracking-widest text-gray-500">Automated Content</span>
                            </div>

                            <div className="space-y-4">
                                <div>
                                    <label className="text-[10px] uppercase text-gray-500 font-bold">Subject</label>
                                    <div className="text-white font-medium mt-1">{emailContent.subject}</div>
                                </div>
                                <div className="h-px bg-white/5 w-full" />
                                <div>
                                    <label className="text-[10px] uppercase text-gray-500 font-bold">Body</label>
                                    <div className="text-gray-300 text-sm whitespace-pre-wrap mt-2 leading-relaxed bg-black/20 p-4 rounded-xl border border-white/5 font-mono">
                                        {emailContent.body.split(/(https?:\/\/[^\s]+)/g).map((part, i) => (
                                            part.match(/(https?:\/\/[^\s]+)/g) ? (
                                                <a key={i} href={part} target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:text-blue-300 underline underline-offset-4 decoration-blue-500/30 font-bold transition-colors">
                                                    {part}
                                                </a>
                                            ) : part
                                        ))}
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div className="text-center bg-blue-500/5 p-4 rounded-xl border border-blue-500/10">
                            <p className="text-xs text-blue-400/80 italic">
                                This is the exact email content generated by the AI agent based on the lead status.
                            </p>
                        </div>
                    </div>
                </motion.div>
            </motion.div>
        </AnimatePresence>
    );
}
