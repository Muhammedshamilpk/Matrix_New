import { motion, AnimatePresence } from "framer-motion";
import {
  X, Mail, Phone, Globe, Building2, Target,
  TrendingUp, Shield, AlertTriangle, CheckCircle2,
  Calendar, DollarSign, Tag, User, Briefcase,
  Zap, Activity, ClipboardList, Info, MessageSquare,
  Database, Fingerprint
} from "lucide-react";

export default function LeadModal({ lead, onClose, viewMode = 'details' }) {
  if (!lead) return null;

  const data = lead.data || {};
  const submission = data.submission || {};
  const context = data.qualification_context || {};
  const signals = data.agent_signals || {};

  const getStatusVariant = (status) => {
    switch (status) {
      case 'HOT': return { color: "text-red-400", bg: "bg-red-500/10", border: "border-red-500/20", icon: Target };
      case 'QUALIFIED': return { color: "text-green-400", bg: "bg-green-500/10", border: "border-green-500/20", icon: CheckCircle2 };
      case 'WARM': return { color: "text-yellow-400", bg: "bg-yellow-500/10", border: "border-yellow-500/20", icon: TrendingUp };
      default: return { color: "text-blue-400", bg: "bg-blue-500/10", border: "border-blue-500/20", icon: Shield };
    }
  };

  const status = getStatusVariant(lead.status);

  // Email Generation Logic (Mirrors Backend)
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
          className="bg-zinc-950 border-l border-white/10 w-full max-w-2xl h-full shadow-2xl flex flex-col relative"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header Section */}
          <div className="p-8 border-b border-white/5 bg-zinc-900/50 shrink-0 flex items-center justify-between">
            {viewMode === 'email' ? (
              <div className="flex items-center gap-4">
                <div className="p-3 bg-zinc-900 rounded-xl border border-white/5">
                  <Mail className="w-6 h-6 text-purple-400" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-white">Email Preview</h2>
                  <p className="text-sm text-gray-500">for {lead.name}</p>
                </div>
              </div>
            ) : (
              <div className="flex items-center gap-4">
                <div>
                  <h2 className="text-2xl font-bold text-white max-w-[300px] truncate">{lead.name || "Anonymous"}</h2>
                  <div className="flex items-center gap-3 text-sm text-gray-400 mt-1">
                    {lead.email && <div className="flex items-center gap-1.5"><Mail className="w-3 h-3" /> {lead.email}</div>}
                  </div>
                </div>
                <div className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border ${status.bg} ${status.color} ${status.border}`}>
                  {lead.status}
                </div>
              </div>
            )}

            <button
              onClick={onClose}
              className="p-2 rounded-full hover:bg-white/10 transition-colors text-gray-400 hover:text-white"
            >
              <X className="w-6 h-6" />
            </button>
          </div>

          {/* Content Based on View Mode */}
          <div className="flex-1 overflow-y-auto custom-scrollbar p-8 space-y-10">

            {viewMode === 'email' ? (
              // EMAIL MODE CONTENT
              <div className="space-y-6">
                <div className="bg-zinc-900 border border-white/10 rounded-2xl p-6">
                  <div className="flex items-center gap-2 mb-4">
                    <Mail className="w-5 h-5 text-gray-400" />
                    <span className="text-xs font-bold uppercase tracking-widest text-gray-500">Automated Email Content</span>
                  </div>

                  <div className="space-y-4">
                    <div>
                      <label className="text-[10px] uppercase text-gray-500 font-bold">Subject</label>
                      <div className="text-white font-medium mt-1">{getEmailPreview().subject}</div>
                    </div>
                    <div className="h-px bg-white/5 w-full" />
                    <div>
                      <label className="text-[10px] uppercase text-gray-500 font-bold">Body</label>
                      <div className="text-gray-300 text-sm whitespace-pre-wrap mt-2 leading-relaxed bg-black/20 p-4 rounded-xl border border-white/5 font-mono">
                        {getEmailPreview().body.split(/(https?:\/\/[^\s]+)/g).map((part, i) => (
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

                <div className="text-center">
                  <p className="text-xs text-gray-500 italic">
                    This email {["HOT", "QUALIFIED", "WARM", "NOT_QUALIFIED", "NURTURE", "REVIEW"].includes(lead.status) ? "was automatically queued/sent" : "will be sent"} based on the status <strong>{lead.status}</strong>.
                  </p>
                </div>
              </div>
            ) : (
              // DETAILS MODE CONTENT (Existing)
              <>
                {/* Score & Confidence */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-zinc-900/50 p-4 rounded-2xl border border-white/5 text-center">
                    <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mb-1">Match Score</p>
                    <p className={`text-4xl font-black ${lead.score >= 0.7 ? 'text-green-400' : lead.score >= 0.4 ? 'text-yellow-400' : 'text-red-400'}`}>
                      {Math.round((lead.score || 0) * 100)}%
                    </p>
                  </div>
                  <div className="bg-zinc-900/50 p-4 rounded-2xl border border-white/5 text-center">
                    <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mb-1">Confidence</p>
                    <p className="text-4xl font-black text-white">
                      {Math.round((lead.confidence || 0) * 100)}%
                    </p>
                  </div>
                </div>

                {/* Submission Data */}
                <section>
                  <h3 className="text-xs font-black text-gray-500 uppercase tracking-[0.2em] mb-4 flex items-center gap-2">
                    <ClipboardList className="w-4 h-4" /> Form Submission
                  </h3>
                  <div className="grid grid-cols-2 gap-4">
                    <DetailItem icon={Briefcase} label="User Role" value={lead.user_role || submission.user_role || lead.job_title} />
                    <DetailItem icon={Shield} label="Decision Maker" value={lead.is_decision_maker || submission.is_decision_maker} />
                    <DetailItem icon={Building2} label="Company Size" value={lead.company_size || submission.company_size} />
                    <DetailItem icon={Globe} label="Website" value={lead.company_website || lead.website || submission.company_website} isLink />
                    <DetailItem icon={Target} label="Intent" value={lead.intent_requirement || submission.intent_requirement} />
                    <DetailItem icon={Activity} label="City" value={lead.city || submission.city} />
                    <DetailItem icon={DollarSign} label="Budget Range" value={lead.budget_range || lead.budget || submission.budget_range} />
                    <DetailItem icon={Calendar} label="Timeline" value={lead.implementation_timeline || lead.timeline || submission.implementation_timeline} />
                    <DetailItem icon={Tag} label="Lead Source" value={lead.source || submission.source} />
                  </div>
                </section>

                {/* CHAT HISTORY */}
                {lead.messages && lead.messages.length > 0 && (
                  <section className="bg-zinc-900/50 border border-white/10 rounded-2xl p-6 relative overflow-hidden backdrop-blur-sm">
                    <h3 className="text-xs font-black text-blue-400 uppercase tracking-[0.2em] mb-6 flex items-center gap-3">
                      <MessageSquare className="w-4 h-4 text-blue-500" /> Conversation History
                    </h3>
                    <div className="space-y-4 max-h-[400px] overflow-y-auto custom-scrollbar pr-2">
                      {lead.messages.map((msg, i) => (
                        <div key={i} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                          <div className={`max-w-[85%] p-4 rounded-2xl text-xs font-medium leading-relaxed shadow-sm ${msg.role === 'user'
                            ? 'bg-blue-600 text-white rounded-br-none'
                            : 'bg-zinc-800 text-gray-200 rounded-bl-none border border-white/5'
                            }`}>
                            <div className="whitespace-pre-wrap">{msg.text}</div>
                            <div className="mt-2 opacity-50 text-[10px] uppercase font-bold tracking-widest flex items-center gap-1">
                              {msg.role === 'user' ? (msg.user_name || 'User') : 'Neo AI'} • {new Date(msg.timestamp || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </section>
                )}

                {/* Message / Narrative */}
                {(data.original_message || submission.message) && (
                  <section className="bg-white/5 border border-white/10 rounded-2xl p-6">
                    <h3 className="text-xs font-black text-gray-400 uppercase tracking-[0.2em] mb-3">Message</h3>
                    <p className="text-gray-200 text-sm leading-relaxed whitespace-pre-wrap">
                      {data.original_message || submission.message}
                    </p>
                  </section>
                )}

                {/* Risk Assessment */}
                <section>
                  <h3 className="text-xs font-black text-gray-500 uppercase tracking-[0.2em] mb-4 flex items-center gap-2">
                    <Shield className="w-4 h-4" /> Risk Analysis
                  </h3>
                  <div className="space-y-2">
                    {lead.risk_flags && lead.risk_flags.length > 0 ? (
                      lead.risk_flags.map((risk, i) => (
                        <div key={i} className="flex items-center gap-3 text-red-400 bg-red-500/10 p-3 rounded-xl border border-red-500/20">
                          <AlertTriangle className="w-4 h-4 shrink-0" />
                          <span className="text-[10px] font-bold uppercase tracking-widest">{risk.replace(/_/g, ' ')}</span>
                        </div>
                      ))
                    ) : (
                      <div className="flex items-center gap-3 text-green-400 bg-green-500/10 p-3 rounded-xl border border-green-500/20">
                        <CheckCircle2 className="w-4 h-4 shrink-0" />
                        <span className="text-[10px] font-bold uppercase tracking-widest">No Risk Flags Detected</span>
                      </div>
                    )}
                  </div>
                </section>

                {/* Raw Data */}
                <section>
                  <h3 className="text-xs font-black text-gray-500 uppercase tracking-[0.2em] mb-4">Raw Metadata</h3>
                  <div className="bg-black/40 rounded-xl p-4 border border-white/5 text-[10px] text-gray-500 font-mono overflow-x-auto">
                    <pre>{JSON.stringify(data, null, 2)}</pre>
                  </div>
                </section>
              </>
            )}

          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

function DetailItem({ icon: Icon, label, value, isLink }) {
  return (
    <div className="bg-white/[0.03] p-5 rounded-3xl border border-white/5 space-y-1.5 transition-all hover:bg-white/[0.07] hover:border-white/20 group">
      <div className="flex items-center gap-2.5">
        <Icon className="w-3.5 h-3.5 text-gray-600 group-hover:text-green-400 transition-colors" />
        <span className="text-[10px] text-gray-500 font-black uppercase tracking-widest">{label}</span>
      </div>
      {isLink && value !== "—" && value ? (
        <a href={value.startsWith('http') ? value : `https://${value}`} target="_blank" rel="noopener noreferrer" className="block text-sm font-bold text-white hover:text-green-400 truncate underline decoration-white/10 decoration-2 underline-offset-4">
          {value}
        </a>
      ) : (
        <div className="text-sm font-bold text-gray-200 truncate">{value || "—"}</div>
      )}
    </div>
  );
}

function SignalValue({ label, res }) {
  const isGood = res?.score > 0.5 || res?.is_real || res?.is_likely_genuine;
  return (
    <div className="bg-white/[0.02] border border-white/5 p-5 rounded-3xl flex flex-col gap-2 transition-all hover:bg-white/[0.04] hover:border-white/10">
      <div className="flex items-center justify-between">
        <span className="text-[10px] text-gray-500 font-black uppercase tracking-widest">{label}</span>
        <div className={`px-2 py-0.5 rounded text-[9px] font-black uppercase ${isGood ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
          {isGood ? 'VALID' : 'WARN'}
        </div>
      </div>
      <p className="text-xs text-gray-300 leading-normal font-medium italic">
        {res?.reason || "Awaiting agent verification..."}
      </p>
    </div>
  );
}

function MetaItem({ label, value }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-gray-500 font-bold uppercase tracking-tight">{label}</span>
      <span className="text-gray-300 font-mono">{value}</span>
    </div>
  );
}
