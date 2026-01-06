import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  LayoutDashboard,
  MessageSquare,
  Mail,
  CheckCircle,
  Settings,
  Search,
  User,
  Zap,
  Activity,
  X,
  Globe,
  Building2,
  DollarSign,
} from "lucide-react";
import axios from "axios";
import LeadModal from "../components/dashboard/LeadModal";
import "../index.css";

const API_URL = "http://127.0.0.1:8000/api/leads";


export default function Dashboard() {
  const [activeTab, setActiveTab] = useState("home");
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedLead, setSelectedLead] = useState(null);

  useEffect(() => {
    fetchLeads();

    // Auto-refresh every 5 seconds for "real-time" feeling
    const interval = setInterval(() => {
      fetchLeads();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const fetchLeads = async () => {
    try {
      // console.log("📡 Fetching leads...");
      const res = await axios.get(API_URL);
      setLeads(Array.isArray(res.data) ? res.data : []);
    } catch (err) {
      console.error("🔥 ERROR fetching leads:", err);
      // setLeads([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-white flex overflow-hidden">

      {/* SIDEBAR */}
      <div className="w-72 bg-zinc-900/40 border-r border-white/5 p-6 space-y-4">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          Matrix <span className="text-green-400">Lead</span>
        </h1>

        <NavItem icon={LayoutDashboard} label="Home" active={activeTab === "home"} onClick={() => setActiveTab("home")} />
        <NavItem icon={User} label="All Leads" active={activeTab === "leads"} onClick={() => setActiveTab("leads")} />
        <NavItem icon={Mail} label="Email" active={activeTab === "email"} onClick={() => setActiveTab("email")} />
        <NavItem icon={MessageSquare} label="Chat" active={activeTab === "chat"} onClick={() => setActiveTab("chat")} />
        <NavItem icon={Settings} label="Settings" active={activeTab === "settings"} onClick={() => setActiveTab("settings")} />
      </div>

      {/* MAIN CONTENT */}
      <div className="flex-1 p-8 space-y-6 overflow-y-auto max-h-screen custom-scrollbar">

        {/* HEADER */}
        <div className="flex justify-between items-center">
          <h2 className="text-3xl font-bold capitalize">{activeTab}</h2>

          <div className="relative">
            <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
            <input
              className="bg-zinc-900 border border-white/10 rounded-xl pl-10 pr-4 py-2 text-sm w-64 text-gray-300"
              placeholder="Search..."
            />
          </div>
        </div>

        {/* HOME TAB – STATS */}
        {activeTab === "home" && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">

            <StatCard label="Total Signals" value={leads.length} icon={Activity} color="blue" />

            <StatCard
              label="Active Intercepts"
              value={leads.filter((l) => l.status === "IN_PROGRESS").length}
              icon={MessageSquare}
              color="yellow"
            />

            <StatCard
              label="Qualified Targets"
              value={leads.filter((l) => ["HOT", "QUALIFIED", "WARM"].includes(l.status)).length}
              icon={CheckCircle}
              color="green"
            />

            <StatCard label="Response Time" value="1.2s" icon={Zap} color="purple" />
          </div>
        )}

        {/* ALL LEADS */}
        {activeTab === "leads" && (
          loading ? (
            <p className="text-gray-400">Loading...</p>
          ) : leads.length === 0 ? (
            <p className="text-gray-500">No leads found.</p>
          ) : (
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              {[...leads].sort((a, b) => b.id - a.id).map((lead, idx) => (
                <LeadCard
                  key={idx}
                  index={idx}
                  lead={lead}
                  onClick={() => setSelectedLead(lead)}
                />
              ))}
            </div>
          )
        )}

        {/* EMAIL TAB */}
        {activeTab === "email" && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <p className="text-gray-400">
                Send emails manually to qualified leads
              </p>
              <div className="text-sm text-gray-500">
                {leads.filter((l) => l.email && ['HOT', 'QUALIFIED', 'WARM'].includes(l.status)).length} leads ready
              </div>
            </div>

            {leads.filter((l) => l.email).length === 0 ? (
              <p className="text-gray-500">No emails available.</p>
            ) : (
              <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
                {[...leads]
                  .filter((l) => l.email)
                  .sort((a, b) => b.id - a.id)
                  .map((lead, idx) => (
                    <EmailLeadCard
                      key={idx}
                      index={idx}
                      lead={lead}
                      onEmailSent={fetchLeads}
                      onClick={() => setSelectedLead(lead)}
                    />
                  ))}
              </div>
            )}
          </div>
        )}

        {/* CHAT TAB */}
        {activeTab === "chat" && (
          leads.filter((l) => l.messages?.some((m) => m.type === "chat")).length === 0 ? (
            <p className="text-gray-500">No chat conversations yet.</p>
          ) : (
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
              {leads
                .filter((l) => l.messages?.some((m) => m.type === "chat"))
                .map((lead, idx) => (
                  <LeadCard
                    key={idx}
                    index={idx}
                    lead={lead}
                    onClick={() => setSelectedLead(lead)}
                  />
                ))}
            </div>
          )
        )}
      </div>

      {/* LEAD DETAILS MODAL */}
      <LeadModal lead={selectedLead} onClose={() => setSelectedLead(null)} />
    </div>
  );
}

/* -------------------- COMPONENTS -------------------- */

function NavItem({ icon: Icon, label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center px-4 py-3 rounded-xl gap-3
      ${active ? "bg-green-500/20 text-green-400 border border-green-500/20" : "text-gray-400 hover:bg-white/10"}`}
    >
      <Icon className="w-5 h-5" />
      {label}
    </button>
  );
}

function StatCard({ label, value, icon: Icon, color }) {
  const colors = {
    blue: "text-blue-400",
    green: "text-green-400",
    yellow: "text-yellow-400",
    purple: "text-purple-400",
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-zinc-900/40 p-5 rounded-2xl border border-white/5"
    >
      <div className="flex justify-between">
        <Icon className={`w-6 h-6 ${colors[color]}`} />
        <span className="text-sm text-gray-400">{label}</span>
      </div>
      <div className="text-3xl font-bold mt-2">{value}</div>
    </motion.div>
  );
}

function LeadCard({ lead, index, onClick }) {
  const getStatusColor = (status) => {
    switch (status) {
      case 'HOT': return 'bg-red-500/20 text-red-400 border-red-500/30';
      case 'QUALIFIED': return 'bg-orange-500/20 text-orange-400 border-orange-500/30';
      case 'WARM': return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
      case 'NURTURE': return 'bg-blue-500/20 text-blue-400 border-blue-500/30';
      case 'REVIEW': return 'bg-gray-500/20 text-gray-400 border-gray-500/30';
      default: return 'bg-zinc-800 text-gray-400 border-white/5';
    }
  };

  return (
    <motion.div
      onClick={onClick}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-zinc-900/40 p-6 rounded-[2rem] border border-white/5 hover:border-green-500/40 transition cursor-pointer relative group overflow-hidden"
    >
      {/* Visual Accent */}
      <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-transparent via-green-500/40 to-transparent" />

      <div className={`absolute top-6 right-6 px-3 py-1 rounded-full text-[10px] font-black tracking-widest border ${getStatusColor(lead.status)}`}>
        {lead.status}
      </div>

      <div className="space-y-4">
        <div>
          <h3 className="text-2xl font-bold group-hover:text-green-400 transition-colors text-white leading-tight">
            {lead.name || "Anonymous"}
          </h3>
          <div className="flex flex-col gap-1 mt-2">
            <p className="text-gray-400 text-sm font-medium">{lead.email}</p>
            {lead.phone && <p className="text-gray-500 text-xs font-mono">{lead.phone}</p>}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 pt-2 text-gray-400">
          {lead.company && (
            <div className="flex items-center gap-1.5 bg-white/5 px-2.5 py-1 rounded-lg border border-white/5 text-xs">
              <Building2 className="w-3 h-3 text-green-400" /> {lead.company}
            </div>
          )}
          {lead.website && (
            <div className="flex items-center gap-1.5 bg-white/5 px-2.5 py-1 rounded-lg border border-white/5 text-xs">
              <Globe className="w-3 h-3 text-green-400" /> {lead.website}
            </div>
          )}
          {lead.budget && (
            <div className="flex items-center gap-1.5 bg-white/5 px-2.5 py-1 rounded-lg border border-white/5 text-xs">
              <DollarSign className="w-3 h-3 text-green-400" /> {lead.budget}
            </div>
          )}
        </div>

        <div className="mt-6 flex items-center justify-between border-t border-white/5 pt-5">
          <div className="flex items-center gap-3">
            <div className="relative">
              <svg className="w-10 h-10 transform -rotate-90">
                <circle cx="20" cy="20" r="18" fill="none" stroke="currentColor" strokeWidth="3" className="text-white/5" />
                <circle cx="20" cy="20" r="18" fill="none" stroke="currentColor" strokeWidth="3"
                  strokeDasharray={113}
                  strokeDashoffset={113 - (113 * (lead.score || 0))}
                  className={`${lead.score >= 0.7 ? 'text-green-400' : lead.score >= 0.4 ? 'text-yellow-400' : 'text-red-400'} transition-all duration-1000`}
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center text-[10px] font-black">
                {Math.round((lead.score || 0) * 100)}%
              </div>
            </div>
            <div>
              <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider leading-none">Match Rank</p>
              <p className="text-xs font-bold text-gray-300 mt-1">Tier: {lead.status}</p>
            </div>
          </div>
          <div className="text-[10px] text-gray-600 font-bold tracking-widest">
            ID: {lead.id}
          </div>
        </div>
      </div>
    </motion.div>
  );
}

function EmailLeadCard({ lead, index, onClick, onEmailSent }) {
  const [sending, setSending] = useState(false);
  const [emailStatus, setEmailStatus] = useState(null);

  const sendEmail = async (e) => {
    e.stopPropagation(); // Prevent card click
    setSending(true);
    setEmailStatus(null);

    try {
      const response = await axios.post(`http://127.0.0.1:8000/api/leads/${lead.id}/send-email`);
      setEmailStatus({ type: 'success', message: 'Email sent successfully!' });
      if (onEmailSent) onEmailSent();

      // Clear success message after 3 seconds
      setTimeout(() => setEmailStatus(null), 3000);
    } catch (error) {
      console.error('Error sending email:', error);
      setEmailStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Failed to send email'
      });

      // Clear error message after 5 seconds
      setTimeout(() => setEmailStatus(null), 5000);
    } finally {
      setSending(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'HOT': return 'bg-red-500/20 text-red-400 border-red-500/30';
      case 'QUALIFIED': return 'bg-orange-500/20 text-orange-400 border-orange-500/30';
      case 'WARM': return 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30';
      case 'NURTURE': return 'bg-blue-500/20 text-blue-400 border-blue-500/30';
      case 'REVIEW': return 'bg-gray-500/20 text-gray-400 border-gray-500/30';
      default: return 'bg-gray-500/20 text-gray-400 border-gray-500/30';
    }
  };

  const canSendEmail = ['HOT', 'QUALIFIED', 'WARM'].includes(lead.status);

  return (
    <motion.div
      onClick={onClick}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-zinc-900/40 p-6 rounded-2xl border border-white/5 hover:border-purple-500/40 transition cursor-pointer relative"
    >
      {/* Status Badge */}
      <div className={`absolute top-4 right-4 px-3 py-1 rounded-full text-xs font-semibold border ${getStatusColor(lead.status)}`}>
        {lead.status}
      </div>

      <h3 className="text-xl font-bold pr-24">{lead.name}</h3>
      <p className="text-gray-400 text-sm mt-1">{lead.email}</p>
      {lead.company && <p className="text-gray-500 text-sm">{lead.company}</p>}

      <div className="mt-4 flex items-center gap-4 text-sm">
        <div>
          <span className="text-gray-500">Score: </span>
          <span className="text-purple-400 font-semibold">
            {lead.score ? `${Math.round(lead.score * 100)}%` : 'N/A'}
          </span>
        </div>
        {lead.confidence && (
          <div>
            <span className="text-gray-500">Confidence: </span>
            <span className="text-blue-400 font-semibold">
              {Math.round(lead.confidence * 100)}%
            </span>
          </div>
        )}
      </div>

      {/* Email Status Message */}
      {emailStatus && (
        <div className={`mt-4 p-3 rounded-lg text-sm ${emailStatus.type === 'success'
          ? 'bg-green-500/20 text-green-400 border border-green-500/30'
          : 'bg-red-500/20 text-red-400 border border-red-500/30'
          }`}>
          {emailStatus.message}
        </div>
      )}

      {/* Send Email Button */}
      <button
        onClick={sendEmail}
        disabled={sending || !canSendEmail}
        className={`mt-4 w-full py-3 rounded-lg font-semibold transition-all flex items-center justify-center gap-2 ${!canSendEmail
          ? 'bg-gray-700/50 text-gray-500 cursor-not-allowed'
          : sending
            ? 'bg-purple-600/50 text-purple-300 cursor-wait'
            : 'bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white'
          }`}
      >
        <Mail className="w-4 h-4" />
        {sending ? 'Sending...' : canSendEmail ? 'Send Email' : 'Not Qualified for Email'}
      </button>

      {!canSendEmail && (
        <p className="text-xs text-gray-500 mt-2 text-center">
          Only HOT, QUALIFIED, and WARM leads can receive emails
        </p>
      )}
    </motion.div>
  );
}




