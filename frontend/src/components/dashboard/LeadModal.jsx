import { motion, AnimatePresence } from "framer-motion";
import {
  X, Mail, Phone, Globe, Building2, Target,
  TrendingUp, Shield, AlertTriangle, CheckCircle2,
  Calendar, DollarSign, Tag, User, Briefcase,
  Zap, Activity, ClipboardList, Info, MessageSquare,
  Database, Fingerprint
} from "lucide-react";

export default function LeadModal({ lead, onClose }) {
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

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/95 backdrop-blur-xl flex items-center justify-center z-50 p-4 md:p-8"
        onClick={onClose}
      >
        <motion.div
          initial={{ scale: 0.95, opacity: 0, y: 30 }}
          animate={{ scale: 1, opacity: 1, y: 0 }}
          exit={{ scale: 0.95, opacity: 0, y: 30 }}
          className="bg-zinc-950 border border-white/10 rounded-[2.5rem] w-full max-w-6xl max-h-[95vh] overflow-hidden flex flex-col shadow-[0_0_100px_-20px_rgba(0,255,100,0.15)] relative"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header Section */}
          <div className="p-8 md:px-12 md:py-10 border-b border-white/5 bg-gradient-to-br from-white/[0.04] to-transparent shrink-0">
            <button
              onClick={onClose}
              className="absolute top-10 right-10 p-2.5 rounded-full bg-white/5 hover:bg-white/10 border border-white/10 transition-all text-gray-400 hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex flex-col md:flex-row md:items-end justify-between gap-8">
              <div className="space-y-4">
                <div className="flex items-center gap-3">
                  <div className={`px-4 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest border ${status.bg} ${status.color} ${status.border}`}>
                    {lead.status}
                  </div>
                  <div className="px-4 py-1.5 rounded-full text-[10px] font-black uppercase tracking-widest border border-white/10 bg-white/5 text-gray-500">
                    ID #{lead.id}
                  </div>
                </div>
                <div>
                  <h2 className="text-5xl md:text-6xl font-bold tracking-tight text-white mb-2">{lead.name || "Anonymous Lead"}</h2>
                  <div className="flex flex-wrap items-center gap-x-8 gap-y-3 text-gray-400 font-medium">
                    <div className="flex items-center gap-2.5"><Mail className="w-4 h-4 text-green-400" /> {lead.email}</div>
                    <div className="flex items-center gap-2.5"><Phone className="w-4 h-4 text-green-400" /> {lead.phone}</div>
                    {lead.company && <div className="flex items-center gap-2.5"><Building2 className="w-4 h-4 text-green-400" /> {lead.company}</div>}
                  </div>
                </div>
              </div>

              <div className="flex items-end gap-10 pb-2">
                <div className="text-right">
                  <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mb-1.5 font-mono">Match Score</p>
                  <p className={`text-6xl font-black tabular-nums tracking-tighter ${lead.score >= 0.7 ? 'text-green-400' : lead.score >= 0.4 ? 'text-yellow-400' : 'text-red-400'}`}>
                    {Math.round((lead.score || 0) * 100)}%
                  </p>
                </div>
                <div className="h-16 w-px bg-white/10 hidden md:block" />
                <div className="text-right">
                  <p className="text-[10px] text-gray-500 font-bold uppercase tracking-widest mb-1.5 font-mono">Agent Conf.</p>
                  <p className="text-5xl font-black text-white">{Math.round((lead.confidence || 0) * 100)}%</p>
                </div>
              </div>
            </div>
          </div>

          {/* Content Area */}
          <div className="flex-1 overflow-y-auto custom-scrollbar p-8 md:p-12 space-y-12">
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-12">

              {/* Left Column (2/3): Lead Deep Dive */}
              <div className="xl:col-span-2 space-y-12">

                {/* Core Attribute Grid */}
                <section>
                  <h3 className="text-[11px] font-black text-gray-500 uppercase tracking-[0.2em] mb-8 flex items-center gap-3">
                    <ClipboardList className="w-4 h-4 text-green-500" /> Submission Inventory
                  </h3>
                  <div className="grid grid-cols-2 lg:grid-cols-3 gap-5">
                    <DetailItem icon={Briefcase} label="Job Title" value={lead.job_title || submission.job_title || "—"} />
                    <DetailItem icon={User} label="Authority" value={lead.authority || submission.authority || "—"} />
                    <DetailItem icon={Building2} label="Company Size" value={lead.company_size || submission.company_size || "—"} />
                    <DetailItem icon={Globe} label="Website" value={lead.website || submission.website || "—"} isLink={true} />
                    <DetailItem icon={DollarSign} label="Budget" value={lead.budget || submission.budget || "—"} />
                    <DetailItem icon={Calendar} label="Timeline" value={lead.timeline || submission.timeline || "—"} />
                    <DetailItem icon={Tag} label="Industry" value={lead.industry || submission.industry || "—"} />
                    <DetailItem icon={Target} label="Lead Source" value={lead.source || submission.source || "—"} />
                    <DetailItem icon={Zap} label="Current Tool" value={lead.current_solution || submission.current_solution || "—"} />
                  </div>
                </section>

                {/* Narrative / Context Section */}
                <section className="bg-white/[0.02] border border-white/5 rounded-[2.5rem] p-10 relative overflow-hidden group">
                  <div className="absolute top-0 right-0 p-8 opacity-5 group-hover:opacity-10 transition-opacity">
                    <MessageSquare className="w-32 h-32 text-green-500" />
                  </div>
                  <h3 className="text-[11px] font-black text-white uppercase tracking-[0.2em] mb-6">Qualification Narrative</h3>
                  <div className="space-y-6 relative z-10">
                    <div className="text-xl text-gray-200 leading-relaxed font-medium italic pr-12 whitespace-pre-wrap">
                      {(typeof data.original_message === 'string' ? data.original_message : context.formatted_message) || submission.message || "No message provided."}
                    </div>
                    {context.pain_points && context.pain_points.length > 0 && (
                      <div className="flex flex-wrap gap-2.5 pt-4">
                        {context.pain_points.map((point, i) => (
                          <span key={i} className="px-4 py-1.5 bg-green-500/10 text-green-400 border border-green-500/20 rounded-full text-[10px] font-black uppercase tracking-widest">
                            {point}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </section>

                {/* RAW REASONING (The "Why") */}
                <section>
                  <h3 className="text-[11px] font-black text-gray-500 uppercase tracking-[0.2em] mb-8 flex items-center gap-3">
                    <Fingerprint className="w-4 h-4 text-purple-500" /> Intelligence Audit
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <SignalValue label="Identity Check" res={signals.name} />
                    <SignalValue label="Email Sanctity" res={signals.email} />
                    <SignalValue label="Company Verification" res={signals.company} />
                    <SignalValue label="Message Intent" res={signals.message} />
                  </div>
                </section>
              </div>

              {/* Right Column (1/3): Risk Profile & Summary */}
              <div className="space-y-8">

                {/* Threat Assessment */}
                <section className="bg-zinc-900 border border-white/10 rounded-[2.5rem] p-8 space-y-8">
                  <div>
                    <h3 className="text-[11px] font-black text-white uppercase tracking-[0.2em] mb-6 flex items-center gap-3">
                      <Shield className="w-4 h-4 text-red-500" /> Threat Assessment
                    </h3>

                    <div className="space-y-3">
                      {lead.risk_flags && lead.risk_flags.length > 0 ? (
                        lead.risk_flags.map((risk, i) => (
                          <div key={i} className="flex items-center gap-4 text-red-400 bg-red-500/10 p-4 rounded-2xl border border-red-500/20 transition-all hover:bg-red-500/20">
                            <AlertTriangle className="w-5 h-5 shrink-0" />
                            <span className="text-[10px] font-black leading-none tracking-widest uppercase">{risk.replace(/_/g, ' ')}</span>
                          </div>
                        ))
                      ) : (
                        <div className="flex items-center gap-4 text-green-400 bg-green-500/10 p-5 rounded-2xl border border-green-500/20">
                          <CheckCircle2 className="w-5 h-5 shrink-0" />
                          <span className="text-[10px] font-black tracking-widest uppercase">Clean Profile</span>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Summary Box */}
                  <div className="pt-8 border-t border-white/5 space-y-4">
                    <h4 className="text-[10px] text-gray-500 font-bold uppercase tracking-widest">Metadata Signature</h4>
                    <div className="bg-black/40 p-5 rounded-2xl space-y-3 border border-white/5 font-mono text-[10px]">
                      <MetaItem label="Created" value={new Date(lead.created_at).toLocaleString()} />
                      <MetaItem label="Source" value={lead.source || "Web Form"} />
                      <MetaItem label="Enriched" value={lead.enriched ? "TRUE" : "FALSE"} />
                    </div>
                  </div>
                </section>

                <div className="p-8 bg-gradient-to-br from-green-500/10 to-transparent border border-green-500/20 rounded-[2rem]">
                  <p className="text-xs text-green-400 font-bold leading-relaxed">
                    SYSTEM VERDICT: {lead.score > 0.7 ? 'Strong Alignment. Proceed to instant engagement.' : 'Processing. Monitor for further signals.'}
                  </p>
                </div>

              </div>
            </div>

            {/* RAW DATA DUMP (EVERY DETAIL) */}
            <section className="pt-12 border-t border-white/5">
              <h3 className="text-[11px] font-black text-gray-500 uppercase tracking-[0.2em] mb-6 flex items-center gap-3">
                <Database className="w-4 h-4" /> Technical Data Stream
              </h3>
              <div className="bg-black/60 rounded-3xl p-8 border border-white/5 font-mono text-[12px] text-gray-400 overflow-x-auto">
                <pre>{JSON.stringify(data, null, 2)}</pre>
              </div>
            </section>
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
