import { useState, useEffect, useRef } from "react";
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
  Send,
  Target,
  Calendar,
  Code
} from "lucide-react";
import axios from "axios";
import LeadModal from "../components/dashboard/LeadModal";
import EmailModal from "../components/dashboard/EmailModal";
import "../index.css";

const API_URL = "http://127.0.0.1:8000/api/leads";


import { useNavigate } from "react-router-dom"; // Add import

export default function Dashboard() {
  const navigate = useNavigate(); // Hook
  const [activeTab, setActiveTab] = useState("home");
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedLead, setSelectedLead] = useState(null);

  useEffect(() => {
    // Check Auth
    const user = localStorage.getItem("userCompany");
    if (!user) {
      navigate('/login');
      return;
    }

    fetchLeads();

    // Auto-refresh fallback (every 2s)
    const interval = setInterval(() => {
      fetchLeads();
    }, 2000);

    // WebSocket Connection
    let ws;
    try {
      ws = new WebSocket("ws://127.0.0.1:8000/ws/chats");

      ws.onopen = () => console.log("✅ WebSocket Connected");

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === "new_message") {
            console.log("📩 New Message Received:", data);
            setLeads(prevLeads => prevLeads.map(lead => {
              if (lead.id === data.lead_id) {
                const newMsgs = [...(lead.messages || []), data.message];
                // Return updated lead
                return { ...lead, messages: newMsgs, updated_at: new Date().toISOString() };
              }
              return lead;
            }));
          }
        } catch (err) {
          console.error("WS Message Parse Error", err);
        }
      };

      ws.onclose = () => console.log("❌ WebSocket Disconnected");

    } catch (e) {
      console.error("WebSocket Connection Error", e);
    }

    return () => {
      clearInterval(interval);
      if (ws) ws.close();
    };
  }, []);

  const fetchLeads = async () => {
    try {
      const res = await axios.get(API_URL);
      const data = Array.isArray(res.data) ? res.data : [];

      // DEBUG LOGGING
      console.log("DEBUG: All Leads Received:", data.length);
      data.forEach(l => {
        if (l.messages && l.messages.length > 0) {
          console.log(`Lead ${l.id} has ${l.messages.length} messages. Last:`, l.messages[l.messages.length - 1]);
        } else if (l.source === 'Telegram') {
          console.log(`Lead ${l.id} is Telegram but has NO messages! Data:`, l);
        }
      });

      setLeads(data);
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
        <h1 className="text-2xl font-bold flex items-center gap-0">
          Matrix<span className="text-green-400">Lead</span>
        </h1>

        <NavItem icon={LayoutDashboard} label="Home" active={activeTab === "home"} onClick={() => setActiveTab("home")} />
        <NavItem icon={User} label="All Leads" active={activeTab === "leads"} onClick={() => setActiveTab("leads")} />
        <NavItem icon={Mail} label="Email" active={activeTab === "email"} onClick={() => setActiveTab("email")} />
        <NavItem icon={MessageSquare} label="Chat" active={activeTab === "chat"} onClick={() => setActiveTab("chat")} />
        <NavItem icon={Code} label="Integrate" active={activeTab === "integrate"} onClick={() => setActiveTab("integrate")} />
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
        {activeTab === "chat" && <ChatInterface leads={leads} onRefresh={fetchLeads} />}

        {/* INTEGRATE TAB */}
        {activeTab === "integrate" && <IntegrationTab />}

        {/* SETTINGS TAB */}
        {activeTab === "settings" && <SettingsTab />}
      </div>

      {/* LEAD DETAILS MODAL */}
      {activeTab === 'email' ? (
        selectedLead && (
          <EmailModal
            key="email-modal"
            lead={selectedLead}
            onClose={() => setSelectedLead(null)}
          />
        )
      ) : (
        selectedLead && (
          <LeadModal
            key="lead-modal"
            lead={selectedLead}
            onClose={() => setSelectedLead(null)}
          />
        )
      )}
    </div>
  );
}

/* -------------------- COMPONENTS -------------------- */

function SettingsTab() {
  const [userContext, setUserContext] = useState(null);

  useEffect(() => {
    const stored = localStorage.getItem("userCompany");
    if (stored) {
      try { setUserContext(JSON.parse(stored)); } catch (e) { }
    }
  }, []);

  if (!userContext) return <div className="text-gray-500">No account details found.</div>;

  return (
    <div className="max-w-4xl space-y-8">
      <h2 className="text-3xl font-bold text-white mb-6">Account Settings</h2>

      <div className="bg-zinc-900/40 border border-white/5 rounded-3xl p-8 space-y-6">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <User className="text-blue-400" />
          Profile Information
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="space-y-2">
            <label className="text-xs font-bold text-gray-500 uppercase tracking-wider">Company Name</label>
            <div className="p-4 bg-black/40 border border-white/10 rounded-xl text-white font-medium text-lg">
              {userContext.name || "N/A"}
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-bold text-gray-500 uppercase tracking-wider">Company Email</label>
            <div className="p-4 bg-black/40 border border-white/10 rounded-xl text-white font-medium text-lg">
              {userContext.email || "N/A"}
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-bold text-gray-500 uppercase tracking-wider">Company Website</label>
            <div className="p-4 bg-black/40 border border-white/10 rounded-xl text-white font-medium text-lg flex items-center gap-2">
              <Globe className="w-4 h-4 text-gray-500" />
              {userContext.website || "N/A"}
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-bold text-gray-500 uppercase tracking-wider">Account ID</label>
            <div className="p-4 bg-black/40 border border-white/10 rounded-xl text-gray-400 font-mono text-sm">
              {userContext.leadId || "SESSION_ID_MISSING"}
            </div>
          </div>
        </div>
      </div>

      <div className="bg-zinc-900/40 border border-white/5 rounded-3xl p-8">
        <h3 className="text-xl font-bold flex items-center gap-2 mb-4">
          <Settings className="text-gray-400" />
          Preferences
        </h3>
        <p className="text-gray-500 text-sm">
          Global settings for your MatrixLead instance will appear here.
        </p>
      </div>
    </div>
  );
}
// ... (omitted) ...

function ChatInterface({ leads, onRefresh }) {
  const messagesEndRef = useRef(null);
  const [selectedChatId, setSelectedChatId] = useState(null);
  const [newMessage, setNewMessage] = useState("");
  const [sendingMsg, setSendingMsg] = useState(false);

  const chatLeads = leads
    .filter(l => l.messages && l.messages.length > 0)
    .sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at));

  // Default to first if none selected
  const activeLead = selectedChatId
    ? chatLeads.find(l => l.id === selectedChatId)
    : chatLeads[0];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [activeLead]);

  const sendMessage = async () => {
    if (!newMessage.trim() || !activeLead) return;
    setSendingMsg(true);
    try {
      await axios.post(`http://127.0.0.1:8000/api/leads/${activeLead.id}/chat`, {
        message: newMessage
      });
      setNewMessage("");
      if (onRefresh) onRefresh();
    } catch (e) {
      console.error("Failed to send message", e);
      alert("Error sending message. " + (e.response?.data?.detail || e.message));
    } finally {
      setSendingMsg(false);
    }
  };

  if (chatLeads.length === 0) return (
    <div className="flex flex-col items-center justify-center h-96 text-gray-500">
      <MessageSquare className="w-16 h-16 mb-4 opacity-20" />
      <p>No conversations found.</p>
    </div>
  );

  return (
    <div className="flex h-[calc(100vh-140px)] bg-zinc-900/40 border border-white/5 rounded-3xl overflow-hidden shadow-2xl">
      {/* Sidebar List */}
      <div className="w-80 border-r border-white/5 overflow-y-auto custom-scrollbar bg-black/20">
        {chatLeads.map(lead => (
          <div
            key={lead.id}
            onClick={() => setSelectedChatId(lead.id)}
            className={`p-5 border-b border-white/5 cursor-pointer hover:bg-white/5 transition-all
                 ${activeLead?.id === lead.id ? 'bg-white/[0.08] border-l-4 border-l-green-500' : 'border-l-4 border-l-transparent text-gray-400'}`}
          >
            <div className="flex justify-between items-start mb-1.5">
              <h4 className={`font-bold text-sm ${activeLead?.id === lead.id ? 'text-white' : 'text-gray-300'}`}>
                {lead.name || "User"}
              </h4>
              <span className="text-[10px] opacity-50 font-mono">
                {new Date(lead.updated_at || Date.now()).toLocaleDateString([], { month: 'short', day: 'numeric' })}
              </span>
            </div>
            <p className="text-xs text-gray-500 line-clamp-2 leading-relaxed">
              {lead.messages[lead.messages.length - 1]?.text}
            </p>
          </div>
        ))}
      </div>

      {/* Chat Window */}
      <div className="flex-1 flex flex-col bg-[#09090b]">
        {activeLead ? (
          <>
            {/* Header */}
            <div className="h-16 px-6 border-b border-white/5 flex justify-between items-center bg-zinc-900/50 backdrop-blur-md">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-xs font-bold ring-2 ring-black">
                  {activeLead.name?.charAt(0) || "U"}
                </div>
                <div>
                  <h3 className="font-bold text-sm text-white">{activeLead.name}</h3>
                  <p className="text-[11px] text-gray-500 flex items-center gap-2">
                    {activeLead.source} • {activeLead.email || "No Email"}
                  </p>
                </div>
              </div>
              <div className={`px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border border-white/10 bg-white/5`}>
                Tier: {activeLead.status}
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-8 space-y-6 custom-scrollbar bg-[url('https://grainy-gradients.vercel.app/noise.svg')] bg-opacity-20">
              <div className="flex flex-col space-y-6">
                {activeLead.messages.map((msg, i) => (
                  <div key={i} className={`flex w-full ${msg.role !== 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[65%] p-4 rounded-3xl text-sm leading-relaxed shadow-lg backdrop-blur-sm
                            ${msg.role !== 'user'
                        ? 'bg-blue-600 text-white rounded-br-sm'
                        : 'bg-zinc-800/80 text-gray-200 rounded-bl-sm border border-white/5'}`}>
                      {msg.text}
                      <div className={`text-[9px] mt-1.5 opacity-40 font-bold uppercase tracking-widest ${msg.role !== 'user' ? 'text-blue-200' : 'text-gray-500'}`}>
                        {msg.role === 'user' ? 'User' : 'Neo AI'} • {new Date(msg.timestamp || Date.now()).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </div>
                    </div>
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </div>
            </div>

            {/* Input Area */}
            <div className="p-4 border-t border-white/5 bg-zinc-900/50">
              <div className="flex gap-2 relative">
                <input
                  className="flex-1 bg-zinc-950 border border-white/10 rounded-xl pl-4 pr-12 py-3 text-sm text-gray-200 focus:outline-none focus:border-green-500/50 transition-colors"
                  placeholder="Type a message to Telegram..."
                  value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                />
                <button
                  onClick={sendMessage}
                  disabled={sendingMsg}
                  className="absolute right-2 top-1.5 bg-green-600 hover:bg-green-500 text-white rounded-lg p-1.5 transition-colors disabled:opacity-50"
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="flex items-center justify-center h-full text-gray-500">Select a conversation</div>
        )}
      </div>
    </div>
  );
}

function IntegrationTab() {
  const [copied, setCopied] = useState(false);
  const [userContext, setUserContext] = useState(null);

  useEffect(() => {
    const stored = localStorage.getItem("userCompany");
    if (stored) {
      try { setUserContext(JSON.parse(stored)); } catch (e) { }
    }
  }, []);

  const companyWebsite = userContext?.website || "yourwebsite.com";
  const companyName = userContext?.name || "Your Company";

  // The simplified snippet to give to the user
  const snippetCode = `
<!-- MatrixLead Qualify Widget -->
<div id="matrix-widget-container"></div>
<script>
(function() {
  const CONFIG = {
    apiUrl: "http://localhost:8000/api/leads", // In production, this would be your hosted URL
    clientName: "${companyName}", // Your Company (The Host)
    telegramLink: "https://t.me/MatrixLead_2026_Bot"
  };

  function createWidget() {
    const container = document.getElementById('matrix-widget-container');
    if(!container) return;

    container.innerHTML = \`
      <style>
        .ml-card { font-family: 'Inter', sans-serif; max-width: 400px; padding: 24px; border: 1px solid #e5e7eb; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); background: white; }
        .ml-header { margin-bottom: 20px; }
        .ml-title { font-size: 18px; font-weight: 700; color: #111; margin: 0 0 4px 0; }
        .ml-subtitle { font-size: 14px; color: #6b7280; margin: 0; }
        .ml-input-group { margin-bottom: 12px; }
        .ml-input { width: 100%; padding: 10px 12px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px; outline: none; transition: 0.2s; box-sizing: border-box; }
        .ml-input:focus { border-color: #000; ring: 2px solid rgba(0,0,0,0.1); }
        .ml-btn { width: 100%; padding: 12px; background: #000; color: #fff; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 14px; margin-top: 8px; }
        .ml-btn:hover { background: #333; }
        .ml-btn:disabled { opacity: 0.7; cursor: wait; }
        .ml-success { text-align: center; display: none; animation: fadeIn 0.5s; }
        .ml-success-icon { font-size: 32px; margin-bottom: 8px; display: block; }
        .ml-link { display: inline-flex; align-items: center; justify-content: center; margin-top: 12px; background: #229ED9; color: white; padding: 10px 20px; border-radius: 99px; text-decoration: none; font-weight: 600; font-size: 14px; width: 100%; box-sizing: border-box; }
        .ml-link:hover { background: #1e8dbf; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
      </style>
      
      <div class="ml-card">
        <div class="ml-header">
          <h3 class="ml-title">Get Started with \${CONFIG.clientName}</h3>
          <p class="ml-subtitle">See if you qualify for our program.</p>
        </div>
        
        <form id="ml-form">
          <div class="ml-input-group">
            <input class="ml-input" name="name" placeholder="Your Full Name" required />
          </div>
          <div class="ml-input-group">
            <input class="ml-input" name="email" type="email" placeholder="Work Email" required />
          </div>
          <div class="ml-input-group">
            <input class="ml-input" name="company" placeholder="Company Name" required />
          </div>
           <div class="ml-input-group">
            <input class="ml-input" name="website" placeholder="Company Website (e.g. tesla.com)" required />
          </div>
          <textarea class="ml-input" name="message" placeholder="Tell us about your needs..." rows="3"></textarea>
          
          <button type="submit" class="ml-btn">Check Eligibility</button>
        </form>

        <div id="ml-success" class="ml-success">
          <span class="ml-success-icon">🎉</span>
          <h4 class="ml-title">We've received your details!</h4>
          <p class="ml-subtitle" style="margin: 8px 0 16px;">Our AI is reviewing your profile. check your email for updates.</p>
          <a href="\${CONFIG.telegramLink}" target="_blank" class="ml-link">
            Chat with Assistant
          </a>
        </div>
      </div>
    \`;

    document.getElementById('ml-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = e.target.querySelector('button');
      btn.textContent = "Analyzing Profile...";
      btn.disabled = true;

      const formData = new FormData(e.target);
      const data = {
        name: formData.get('name'),
        email: formData.get('email'),
        company: formData.get('company'), // Lead's Company
        website: formData.get('website'), // Lead's Website
        job_title: formData.get('job_title') || "Contact",
        source: "external_widget", 
        data: {
             message: formData.get('message'),
             source: "external_widget",
             client_account: "${companyName}" // Tagging the host
        }
      };

      try {
        await fetch(CONFIG.apiUrl, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(data)
        });
        
        // Success UI
        e.target.style.display = 'none';
        document.getElementById('ml-success').style.display = 'block';
        document.querySelector('.ml-header').style.display = 'none';
        
      } catch (err) {
        alert("Connection Error. Please try again.");
        btn.textContent = "Try Again";
        btn.disabled = false;
      }
    });
  }
  
  // Initialize
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', createWidget);
  else createWidget();
})();
</script>
  `.trim();

  const handleCopy = () => {
    navigator.clipboard.writeText(snippetCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-6">
      <div className="bg-zinc-900/40 p-8 rounded-3xl border border-white/5">
        <h2 className="text-2xl font-bold text-white mb-2">Connect Your Website</h2>
        <p className="text-gray-400 mb-6 max-w-2xl">
          Copy the code snippet below and paste it into your company website's HTML source code.
          This will create a lead qualification form linked to <strong>{companyWebsite}</strong>.
        </p>

        <div className="relative group">
          <div className="absolute top-4 right-4">
            <button
              onClick={handleCopy}
              className="bg-white/10 hover:bg-white/20 text-white px-4 py-2 rounded-lg text-xs font-bold transition-all flex items-center gap-2"
            >
              {copied ? <CheckCircle className="w-4 h-4 text-green-400" /> : <Code className="w-4 h-4" />}
              {copied ? "COPIED" : "COPY CODE"}
            </button>
          </div>
          <pre className="bg-black/50 p-6 rounded-2xl border border-white/10 text-gray-300 font-mono text-xs overflow-x-auto custom-scrollbar">
            {snippetCode}
          </pre>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-zinc-900/40 p-6 rounded-3xl border border-white/5">
          <h3 className="font-bold text-white mb-2 flex items-center gap-2">
            <Zap className="w-5 h-5 text-yellow-400" />
            Instant Qualification
          </h3>
          <p className="text-sm text-gray-400">
            Leads submitted via this widget will be automatically scored by our AI based on your configured criteria.
          </p>
        </div>
        <div className="bg-zinc-900/40 p-6 rounded-3xl border border-white/5">
          <h3 className="font-bold text-white mb-2 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-blue-400" />
            Telegram Integration
          </h3>
          <p className="text-sm text-gray-400">
            Approved leads are automatically invited to your Telegram bot for instant engagement.
          </p>
        </div>
      </div>
    </div>
  );
}

/* -------------------- HELPER COMPONENTS (RESTORED) -------------------- */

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
          <div className="flex items-center gap-1.5 bg-white/5 px-2.5 py-1 rounded-lg border border-white/5 text-xs">
            <Target className="w-3 h-3 text-blue-400" /> {lead.source || "Web"}
          </div>
          <div className="flex items-center gap-1.5 bg-white/5 px-2.5 py-1 rounded-lg border border-white/5 text-xs">
            <Calendar className="w-3 h-3 text-gray-500" /> {new Date(lead.created_at || Date.now()).toLocaleDateString()}
          </div>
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

function EmailLeadCard({ lead, index, onClick }) {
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
      className="bg-zinc-900/40 p-6 rounded-2xl border border-white/5 hover:border-purple-500/40 transition cursor-pointer relative group"
    >
      <div className={`absolute top-4 right-4 px-3 py-1 rounded-full text-xs font-semibold border ${getStatusColor(lead.status)}`}>
        {lead.status}
      </div>

      <h3 className="text-xl font-bold pr-24 text-white group-hover:text-purple-400 transition-colors">{lead.name}</h3>
      <p className="text-gray-400 text-sm mt-1">{lead.email}</p>
      {lead.company && <p className="text-gray-500 text-sm">{lead.company}</p>}

      <div className="mt-4 flex items-center justify-between">
        <div className="flex items-center gap-4 text-sm">
          <div>
            <span className="text-gray-500">Score: </span>
            <span className="text-purple-400 font-semibold">
              {lead.score ? `${Math.round(lead.score * 100)}%` : 'N/A'}
            </span>
          </div>
          {lead.confidence && (
            <div>
              <span className="text-gray-500">Conf: </span>
              <span className="text-blue-400 font-semibold">
                {Math.round(lead.confidence * 100)}%
              </span>
            </div>
          )}
        </div>

        <button className="text-xs bg-white/5 hover:bg-white/10 border border-white/10 px-3 py-2 rounded-lg text-gray-300 transition-colors">
          View Auto-Email
        </button>
      </div>

      <div className="mt-4 pt-3 border-t border-white/5 flex items-center gap-2 text-[10px] text-green-400 font-bold uppercase tracking-wider opacity-70">
        <div className="w-1.5 h-1.5 rounded-full bg-green-500" />
        Automated Sequence Active
      </div>
    </motion.div>
  );
}




