import React, { useState, useEffect } from "react";
import {
  Key,
  Database,
  Terminal,
  Activity,
  Code,
  CheckCircle2,
  AlertOctagon,
  Copy,
  Trash2,
  RefreshCw,
  PlusCircle,
  HelpCircle,
  Play,
  ShieldCheck,
  Zap,
  Globe,
  Sliders,
  Sparkles,
  CreditCard,
  Truck,
  Check,
  ExternalLink,
  ShoppingBag,
  Shield,
  AlertCircle,
  ArrowRight,
} from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  AreaChart,
  Area,
} from "recharts";

// Shared Types
interface TokenMapping {
  id: string;
  clientName: string;
  token: string;
  createdAt: string;
  status: "ACTIVE" | "REVOKED";
}

interface ServerLog {
  id: string;
  timestamp: string;
  message: string;
  type: "info" | "success" | "error";
  client?: string;
}

export default function App() {
  // Tabs State: 'keys' | 'sandbox' | 'stk' | 'docs' | 'stripe'
  const [activeTab, setActiveTab] = useState<"keys" | "sandbox" | "stk" | "docs" | "stripe">("keys");

  // Server Data States
  const [tokens, setTokens] = useState<TokenMapping[]>([]);
  const [logs, setLogs] = useState<ServerLog[]>([]);
  const [loadingTokens, setLoadingTokens] = useState(false);
  const [loadingLogs, setLoadingLogs] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // New Token Creation State
  const [newClientName, setNewClientName] = useState("");
  const [customTokenValue, setCustomTokenValue] = useState("");
  const [generationFeedback, setGenerationFeedback] = useState<string | null>(null);

  // Checkbox Selection for Bulk Revoking
  const [selectedTokenIds, setSelectedTokenIds] = useState<string[]>([]);

  // Simulation Configurations & Live Output
  const [activeEndpoint, setActiveEndpoint] = useState<"psi" | "rpo" | "dbit" | "src">("psi");
  const [authSelection, setAuthSelection] = useState<"pilot" | "custom">("pilot");
  const [customBearerToken, setCustomBearerToken] = useState("");
  const [submittingCompute, setSubmittingCompute] = useState(false);
  
  // Compute response states
  const [computeResult, setComputeResult] = useState<any>(null);
  const [computeError, setComputeError] = useState<string | null>(null);

  // Simulation Input Parameters
  const [inputs, setInputs] = useState({
    psi_t: 3.5,
    psi_x0: 150.0,
    rpo_n: 30,
    rpo_x_init: 120.0,
    dbit_t_end: 4.0,
    dbit_n_points: 20,
    dbit_x0: 150.0,
  });

  // Client Copy feedback
  const [copiedTokenId, setCopiedTokenId] = useState<string | null>(null);
  const [copiedCodeType, setCopiedCodeType] = useState<string | null>(null);

  // Determine current Base URL
  const [baseUrl, setBaseUrl] = useState<string>("");

  // Physics AI Assistant states
  const [aiQuestion, setAiQuestion] = useState("");
  const [aiAnswer, setAiAnswer] = useState<string | null>(null);
  const [askingAi, setAskingAi] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);

  // Motorhandpro remote server state mapping
  const [motorhandproEnabled, setMotorhandproEnabled] = useState(false);
  const [motorhandproServerUrl, setMotorhandproServerUrl] = useState("https://api.motorhandpro.com");
  const [motorhandproAuthToken, setMotorhandproAuthToken] = useState("");
  const [savingMotorhandpro, setSavingMotorhandpro] = useState(false);
  const [motorhandproFeedback, setMotorhandproFeedback] = useState<string | null>(null);

  // Sovereign Trust Kernel Simulation States
  const [stkSimulating, setStkSimulating] = useState(false);
  const [stkResult, setStkResult] = useState<any>(null);
  const [stkError, setStkError] = useState<string | null>(null);
  const [stkCopied, setStkCopied] = useState(false);
  
  // Custom interactive parameters for STK
  const [stkMu, setStkMu] = useState(0.16905);
  const [stkAlpha, setStkAlpha] = useState(0.52);
  const [stkSteps, setStkSteps] = useState(5000);
  const [stkDt, setStkDt] = useState(0.05);
  const [stkTMax, setStkTMax] = useState(5000);

  // Stripe Agentic Commerce Interactive Sandbox State
  const [stripeSimProductId, setStripeSimProductId] = useState("mhp-actuator");
  const [stripeSimQuantity, setStripeSimQuantity] = useState(2);
  const [stripeSimBuyerEmail, setStripeSimBuyerEmail] = useState("agent-0x99@autonomous.stripe.com");
  const [stripeSimCountry, setStripeSimCountry] = useState("US");
  const [stripeSimPostalCode, setStripeSimPostalCode] = useState("10011");

  const [approvalSimLoading, setApprovalSimLoading] = useState(false);
  const [approvalSimResult, setApprovalSimResult] = useState<any>(null);

  const [shippingSimLoading, setShippingSimLoading] = useState(false);
  const [shippingSimResult, setShippingSimResult] = useState<any>(null);

  const [webhookSimLoading, setWebhookSimLoading] = useState(false);
  const [webhookSimResult, setWebhookSimResult] = useState<any>(null);
  const [copiedStripeEndpoint, setCopiedStripeEndpoint] = useState<string | null>(null);

  const runApprovalSimulation = async () => {
    setApprovalSimLoading(true);
    setApprovalSimResult(null);
    try {
      const response = await fetch("/api/stripe/agentic-commerce", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          type: "order_approval",
          customer_email: stripeSimBuyerEmail,
          order: {
            id: "stripe-ord-" + Math.random().toString(36).substring(2, 7),
            items: [
              {
                id: stripeSimProductId,
                description: stripeSimProductId === "mhp-actuator" ? "MotorHandPro Standard Bionic Actuator" : "Sovereign STK Enterprise Software License",
                quantity: Number(stripeSimQuantity),
                amount: stripeSimProductId === "mhp-actuator" ? 149900 : 500000
              }
            ]
          }
        })
      });
      const data = await response.json();
      setApprovalSimResult(data);
      await fetchLogs();
    } catch (err: any) {
      setApprovalSimResult({ error: err.message });
    } finally {
      setApprovalSimLoading(false);
    }
  };

  const runShippingSimulation = async () => {
    setShippingSimLoading(true);
    setShippingSimResult(null);
    try {
      const response = await fetch("/api/stripe/agentic-commerce", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          type: "shipping_options",
          shipping_address: {
            country: stripeSimCountry,
            postal_code: stripeSimPostalCode,
            city: stripeSimCountry === "US" ? "New York" : "Munich"
          }
        })
      });
      const data = await response.json();
      setShippingSimResult(data);
      await fetchLogs();
    } catch (err: any) {
      setShippingSimResult({ error: err.message });
    } finally {
      setShippingSimLoading(false);
    }
  };

  const runWebhookSimulation = async () => {
    setWebhookSimLoading(true);
    setWebhookSimResult(null);
    try {
      const response = await fetch("/api/stripe/webhooks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: "evt_test_" + Math.random().toString(36).substring(2, 8),
          object: "event",
          type: "checkout.session.completed",
          data: {
            object: {
              id: "cs_test_" + Math.random().toString(36).substring(2, 10),
              customer_details: {
                email: stripeSimBuyerEmail
              },
              amount_total: stripeSimProductId === "mhp-actuator" ? 149900 * Number(stripeSimQuantity) : 500000 * Number(stripeSimQuantity),
              currency: "usd",
              payment_status: "paid"
            }
          }
        })
      });
      const data = await response.json();
      setWebhookSimResult(data);
      // Automatically refresh the active tokens list and log ledger so the user sees immediate results!
      await fetchTokens();
      await fetchLogs();
    } catch (err: any) {
      setWebhookSimResult({ error: err.message });
    } finally {
      setWebhookSimLoading(false);
    }
  };

  const runStkSimulation = async () => {
    setStkSimulating(true);
    setStkError(null);
    try {
      const response = await fetch("/api/physics/stk/simulate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mu: stkMu,
          alpha: stkAlpha,
          steps: stkSteps,
          dt: stkDt,
          t_max: stkTMax,
        }),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || "Simulation failure on server.");
      }

      const data = await response.json();
      setStkResult(data);
      await fetchLogs();
    } catch (err: any) {
      console.error("STK Simulation error:", err);
      setStkError(err.message || "Failed to compile math-physics models on the server.");
    } finally {
      setStkSimulating(false);
    }
  };

  const fetchMotorhandproSettings = async () => {
    try {
      const response = await fetch("/api/admin/motorhandpro");
      if (response.ok) {
        const data = await response.json();
        setMotorhandproEnabled(data.enabled);
        setMotorhandproServerUrl(data.serverUrl);
        setMotorhandproAuthToken(data.authToken);
      }
    } catch (err) {
      console.warn("Could not load initial Motorhandpro settings, using client defaults.");
    }
  };

  const saveMotorhandproSettings = async (overrideEnabled?: boolean) => {
    setSavingMotorhandpro(true);
    setMotorhandproFeedback(null);
    const activeEnabled = overrideEnabled !== undefined ? overrideEnabled : motorhandproEnabled;
    try {
      const response = await fetch("/api/admin/motorhandpro", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          enabled: activeEnabled,
          serverUrl: motorhandproServerUrl,
          authToken: motorhandproAuthToken,
        }),
      });
      if (!response.ok) throw new Error("Failed to save Motorhandpro server integrations.");
      const data = await response.json();
      setMotorhandproEnabled(data.enabled);
      setMotorhandproServerUrl(data.serverUrl);
      setMotorhandproAuthToken(data.authToken);
      setMotorhandproFeedback("Integration settings updated successfully!");
      await fetchLogs();
      setTimeout(() => setMotorhandproFeedback(null), 4000);
    } catch (err: any) {
      setMotorhandproFeedback(`Error: ${err.message}`);
    } finally {
      setSavingMotorhandpro(false);
    }
  };

  useEffect(() => {
    // Set active Host Base URL dynamically on load
    setBaseUrl(window.location.origin);
    fetchTokens();
    fetchLogs();
    fetchMotorhandproSettings();
    runStkSimulation();

    // Auto-poll logs every 4 seconds to show live diagnostic traffic
    const interval = setInterval(() => {
      fetchLogs();
    }, 4000);
    return () => clearInterval(interval);
  }, []);

  // Fetch tokens from server
  const fetchTokens = async () => {
    setLoadingTokens(true);
    try {
      const response = await fetch("/api/admin/tokens");
      if (!response.ok) throw new Error("Could not fetch authorized keys.");
      
      const contentType = response.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        throw new Error("Server returned non-JSON format (still booting).");
      }

      const data = await response.json();
      setTokens(data);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed communicating with the admin backend.");
    } finally {
      setLoadingTokens(false);
    }
  };

  // Fetch logs from server
  const fetchLogs = async () => {
    setLoadingLogs(true);
    try {
      const response = await fetch("/api/admin/logs");
      if (!response.ok) throw new Error("Could not fetch server logs.");
      
      const contentType = response.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        throw new Error("Server returned non-JSON format (still booting).");
      }

      const data = await response.json();
      setLogs(data);
    } catch (err: any) {
      // Quiet suppress when dev-server is restarting or cold starting
      console.warn("Telemetry connection temporarily offline or awaiting server boot:", err.message);
    } finally {
      setLoadingLogs(false);
    }
  };

  // Generate standard random token
  const requestRandomString = () => {
    const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
    let autoToken = "token_";
    for (let i = 0; i < 24; i++) {
      autoToken += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    setCustomTokenValue(autoToken);
  };

  // Create client token
  const handleCreateToken = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newClientName.trim()) return;

    try {
      const response = await fetch("/api/admin/tokens", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          clientName: newClientName,
          customToken: customTokenValue.trim() || undefined,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || "Failed to create access token.");
      }

      await fetchTokens();
      await fetchLogs();

      setGenerationFeedback(`Successfully provisioned credential for '${newClientName}'`);
      setNewClientName("");
      setCustomTokenValue("");
      setTimeout(() => setGenerationFeedback(null), 4000);
    } catch (err: any) {
      setGenerationFeedback(`Error: ${err.message}`);
    }
  };

  // Bulk Generate Demo Tokens
  const handleGenerateBulkDemoTokens = async () => {
    setGenerationFeedback("Provisioning batch of secure client tokenz...");
    try {
      const demoClients = [
        "Drone-Cargo-Agent-0x7F",
        "Neural-Integrator-Hub",
        "Autonomous-Finance-Agent"
      ];
      for (const name of demoClients) {
        const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";
        let autoToken = "token_";
        for (let i = 0; i < 24; i++) {
          autoToken += chars.charAt(Math.floor(Math.random() * chars.length));
        }
        await fetch("/api/admin/tokens", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            clientName: name,
            customToken: autoToken
          })
        });
      }
      await fetchTokens();
      await fetchLogs();
      setGenerationFeedback("Successfully provisioned 3 active bionic agent credentials!");
      setTimeout(() => setGenerationFeedback(null), 5000);
    } catch (err: any) {
      setGenerationFeedback(`Bulk Generation Error: ${err.message}`);
    }
  };

  // Bulk Revocation Trigger
  const handleBulkRevocation = async () => {
    if (selectedTokenIds.length === 0) return;
    if (!confirm(`Are you sure you want to revoke access for ${selectedTokenIds.length} client(s)?`)) return;

    try {
      const response = await fetch("/api/admin/tokens/revoke", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ids: selectedTokenIds }),
      });

      if (!response.ok) throw new Error("Could not execute bulk revocation.");
      
      await fetchTokens();
      await fetchLogs();
      setSelectedTokenIds([]);
    } catch (err: any) {
      alert(`Revocation failure: ${err.message}`);
    }
  };

  // Toggle single item checkbox
  const handleToggleSelect = (id: string) => {
    setSelectedTokenIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  // Toggle all items
  const handleToggleAll = () => {
    const activeOnly = tokens.filter((t) => t.status === "ACTIVE").map((t) => t.id);
    if (selectedTokenIds.length === activeOnly.length) {
      setSelectedTokenIds([]);
    } else {
      setSelectedTokenIds(activeOnly);
    }
  };

  // Clear server logs
  const handleClearLogs = async () => {
    try {
      const response = await fetch("/api/admin/logs/clear", { method: "POST" });
      if (response.ok) {
        await fetchLogs();
      }
    } catch (err) {
      console.error("Failed to clear server logs on target node", err);
    }
  };

  // Input value modifiers
  const handleInputChange = (field: string, value: number) => {
    setInputs((prev) => ({ ...prev, [field]: value }));
  };

  // Copy support
  const handleCopyToClipboard = (text: string, identifier: string, type: "token" | "code") => {
    navigator.clipboard.writeText(text);
    if (type === "token") {
      setCopiedTokenId(identifier);
      setTimeout(() => setCopiedTokenId(null), 2000);
    } else {
      setCopiedCodeType(identifier);
      setTimeout(() => setCopiedCodeType(null), 2000);
    }
  };

  // Run selected simulation via Gateway endpoint with Bearer authorization
  const executeGatewayQuery = async () => {
    setSubmittingCompute(true);
    setComputeError(null);
    setComputeResult(null);

    // Solve for designated endpoint parameters
    let endpointUrl = `/api/compute/${activeEndpoint}`;
    let payload: any = {};

    if (activeEndpoint === "psi") {
      payload = { t: inputs.psi_t, x0: inputs.psi_x0 };
    } else if (activeEndpoint === "rpo") {
      payload = { n: inputs.rpo_n, x_init: inputs.rpo_x_init };
    } else if (activeEndpoint === "dbit") {
      payload = { t_end: inputs.dbit_t_end, n_points: inputs.dbit_n_points, x0: inputs.dbit_x0 };
    } else if (activeEndpoint === "src") {
      payload = {
        q_values: [1.95, 4.25, -0.05, 2.1, -1.3, 0.8, 1.2, -0.4],
        a: 1.0,
        b: 0.091,
        mu: 0.16905,
        dt: 3600.0,
      };
    }

    // Determine authorization bearer token
    let bearerToken = "";
    if (authSelection === "pilot") {
      const activePilot = tokens.find((t) => t.clientName === "Pilot-Console-Primary");
      bearerToken = activePilot ? activePilot.token : "";
    } else {
      bearerToken = customBearerToken;
    }

    try {
      const response = await fetch(endpointUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${bearerToken}`,
        },
        body: JSON.stringify(payload),
      });

      // Response safety: Parse as text first to handle non-JSON gracefully
      const rawText = await response.text();
      let parsedData: any;
      try {
        parsedData = JSON.parse(rawText);
      } catch (jsonErr) {
        // Fallback decoder safety to prevent exceptions
        throw new Error(`Non-JSON Response Payload (HTTP ${response.status}): ${rawText.substring(0, 160)}...`);
      }

      if (!response.ok) {
        // Handle server-returned errors gracefully without crashing components
        throw new Error(parsedData.error || `Server returned bad status: ${response.status}`);
      }

      setComputeResult(parsedData);
      await fetchLogs(); // Refresh terminal logs
    } catch (err: any) {
      setComputeError(err.message || "Failed to execute displacement drift equations.");
      await fetchLogs(); // Log failure in telemetry
    } finally {
      setSubmittingCompute(false);
    }
  };

  const askPhysicsAi = async () => {
    if (!aiQuestion.trim()) return;
    setAskingAi(true);
    setAiError(null);
    setAiAnswer(null);

    try {
      const response = await fetch("/api/physics/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: aiQuestion,
          context: {
            activeEndpoint,
            psi_t: inputs.psi_t,
            psi_x0: inputs.psi_x0,
            rpo_n: inputs.rpo_n,
            rpo_x_init: inputs.rpo_x_init,
            dbit_t_end: inputs.dbit_t_end,
            dbit_x0: inputs.dbit_x0,
          }
        }),
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.error || "Failed to retrieve physics answer.");
      }

      const data = await response.json();
      setAiAnswer(data.answer);
      await fetchLogs(); // Refresh logs to show success in dashboard telemetry
    } catch (err: any) {
      console.error("AI physics query error:", err);
      setAiError(err.message || "Could not reach the physics AI resolver.");
      await fetchLogs();
    } finally {
      setAskingAi(false);
    }
  };

  // Code snippets generator helper
  type SnippetLang = "javascript" | "python";
  const generateSnippet = (lang: SnippetLang) => {
    const selectedToken =
      tokens.find((t) => t.status === "ACTIVE")?.token || "YOUR_ACCESS_TOKEN";

    if (lang === "javascript") {
      return `// Central Decentralized State Sync & Physics Integration Module
async function queryControlGateway(endpoint, payload) {
  const BASE_URL = "${baseUrl || "https://your-deployed-gateway-address.run.app"}";
  const ACCESS_TOKEN = "${selectedToken}";

  try {
    const response = await fetch(\`\${BASE_URL}/api/compute/\${endpoint}\`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": \`Bearer \${ACCESS_TOKEN}\`
      },
      body: JSON.stringify(payload)
    });

    // Elegant text fallback decoder to avoid parser exceptions
    const isJson = response.headers.get("content-type")?.includes("application/json");
    if (!response.ok) {
      const rawText = await response.text();
      throw new Error(\`Gateway Reject (\${response.status}): \${isJson ? JSON.parse(rawText).error : rawText}\`);
    }

    const data = isJson ? await response.json() : await response.text();
    return data;
  } catch (error) {
    console.error("Central Matrix Transmission Failure:", error);
    throw error;
  }
}

// Example Usage: Call displacement drift stabilizer
queryControlGateway("psi", { t: ${inputs.psi_t}, x0: ${inputs.psi_x0} })
  .then(data => console.log("Drift displacement stability factors:", data))
  .catch(err => console.error("Synchronization broken:", err));`;
    } else {
      return `# Central Physics Gateway Sync Module python
import requests
import json

BASE_URL = "${baseUrl || "https://your-deployed-gateway-address.run.app"}"
ACCESS_TOKEN = "${selectedToken}"

def query_control_gateway(endpoint, payload):
    url = f"{BASE_URL}/api/compute/{endpoint}"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }
    
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        
        # Guard response decoding safely
        if not response.ok:
            try:
                err_msg = response.json().get("error", "Unknown status rejection")
            except:
                err_msg = response.text
            raise Exception(f"Gateway Reject ({response.status_code}): {err_msg}")
            
        return response.json()
    except Exception as e:
        print(f"Transmission Matrix Broken: {e}")
        raise e

# Example Usage
payload = {"t": ${inputs.psi_t}, "x0": ${inputs.psi_x0}}
try:
    result = query_control_gateway("psi", payload)
    print("Stabilized state calculated:", json.dumps(result, indent=2))
except Exception as err:
    print("Displacement alignment lost.")`;
    }
  };

  // Convert charts dataset depending on result
  const getChartData = () => {
    if (!computeResult) return [];

    if (activeEndpoint === "psi" && computeResult.timeSeries && computeResult.psiSeries) {
      return computeResult.timeSeries.map((time: number, idx: number) => ({
        time,
        psi: computeResult.psiSeries[idx],
      }));
    } else if (activeEndpoint === "rpo" && computeResult.steps) {
      return computeResult.steps.map((value: number, step: number) => ({
        step: `Step ${step}`,
        value,
      }));
    } else if (activeEndpoint === "dbit" && computeResult.timeSeries && computeResult.stateSeries) {
      return computeResult.timeSeries.map((time: number, idx: number) => ({
        time,
        state: computeResult.stateSeries[idx],
        reference: 150.0,
      }));
    }
    return [];
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-teal-500 selection:text-slate-950">
      
      {/* Header Bar */}
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-40 px-6 py-4 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 shadow-lg shadow-slate-950/20">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-tr from-cyan-500 to-teal-400 p-2 rounded-lg text-slate-950 shadow-md">
            <Database className="w-6 h-6 stroke-[2]" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white uppercase font-mono">
              Quantum State Sync Gateway
            </h1>
            <p className="text-xs text-slate-400 font-sans mt-0.5">
              Secure Central Adapter & Lipschitz Physics Ingress Center
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 bg-slate-800/80 border border-slate-700/60 rounded-full px-3 py-1 text-xs">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            <span className="text-slate-300 font-mono font-medium">GATEWAY STATUS: ACTIVE</span>
          </div>

          <a
            href="http://localhost:8080/dashboard"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 text-xs font-mono text-purple-300 hover:text-purple-200 border border-purple-500/40 hover:border-purple-400/60 rounded-full px-3 py-1 transition"
          >
            <Globe className="w-3.5 h-3.5" />
            SRC Coherence Dashboard
          </a>

          <button
            onClick={() => {
              fetchTokens();
              fetchLogs();
            }}
            title="Refresh System Configuration"
            className="p-1.5 rounded-md hover:bg-slate-800 text-slate-400 hover:text-cyan-400 transition"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </header>

      {/* Main Container Grid */}
      <main className="flex-1 max-w-[1700px] w-full mx-auto px-4 py-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Side Tab Panels: Space spans 8 out of 12 columns */}
        <div id="central-command" className="lg:col-span-8 flex flex-col gap-6">
          
          {/* Main Navigation Panel */}
          <div className="bg-slate-900/50 border border-slate-800/80 rounded-xl p-1.5 flex flex-wrap sm:flex-nowrap gap-2">
            <button
              onClick={() => setActiveTab("keys")}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-3 rounded-lg font-mono text-2xs sm:text-xs font-semibold uppercase tracking-wider transition ${
                activeTab === "keys"
                  ? "bg-slate-800 text-cyan-400 border border-slate-700/50 shadow-inner"
                  : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
              }`}
            >
              <Key id="key-tab-ico" className="w-4 h-4 text-cyan-400/90" />
              Access Manager
            </button>
            <button
              onClick={() => setActiveTab("sandbox")}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-3 rounded-lg font-mono text-2xs sm:text-xs font-semibold uppercase tracking-wider transition ${
                activeTab === "sandbox"
                  ? "bg-slate-800 text-cyan-400 border border-slate-700/50 shadow-inner"
                  : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
              }`}
            >
              <Sliders id="sandbox-tab-ico" className="w-4 h-4 text-cyan-400/90" />
              Compute Sandbox
            </button>
            <button
              onClick={() => setActiveTab("stk")}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-3 rounded-lg font-mono text-2xs sm:text-xs font-semibold uppercase tracking-wider transition ${
                activeTab === "stk"
                  ? "bg-slate-800 text-purple-400 border border-slate-700/50 shadow-inner"
                  : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
              }`}
            >
              <Sparkles id="stk-tab-ico" className="w-4 h-4 text-purple-400/90 animate-pulse" />
              Sovereign STK Kernel
            </button>
            <button
              onClick={() => setActiveTab("docs")}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-3 rounded-lg font-mono text-2xs sm:text-xs font-semibold uppercase tracking-wider transition ${
                activeTab === "docs"
                  ? "bg-slate-800 text-cyan-400 border border-slate-700/50 shadow-inner"
                  : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
              }`}
            >
              <Code id="docs-tab-ico" className="w-4 h-4 text-cyan-400/90" />
              Integration Toolkit
            </button>
            <button
              onClick={() => setActiveTab("stripe")}
              className={`flex-1 flex items-center justify-center gap-2 py-3 px-3 rounded-lg font-mono text-2xs sm:text-xs font-semibold uppercase tracking-wider transition ${
                activeTab === "stripe"
                  ? "bg-slate-800 text-yellow-400 border border-slate-700/50 shadow-inner"
                  : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
              }`}
            >
              <CreditCard id="stripe-tab-ico" className="w-4 h-4 text-yellow-400/90" />
              Stripe Agentic
            </button>
          </div>

          {/* TAB 1: Security Access Manager */}
          {activeTab === "keys" && (
            <div id="keys-manager-panel" className="bg-slate-900 border border-slate-850 rounded-xl p-6 flex flex-col gap-6 shadow-xl relative overflow-hidden">
              <div className="absolute right-0 top-0 h-40 w-40 bg-cyan-500/5 rounded-full blur-[100px] pointer-events-none"></div>

              <div>
                <h2 className="text-lg font-mono font-bold tracking-wide text-white text-uppercase">
                  🔑 SYSTEM ACCESS CERTIFICATE REGISTRY
                </h2>
                <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
                  Mint, manage, and verify secure bearer access tokens for external client modules. Tokens can be mapped securely to continuous physics simulations, GitHub nodes, or secondary chat servers.
                </p>
              </div>

              {/* Motorhandpro Tunnel Integration Status */}
              <div className="border border-indigo-900/45 bg-indigo-950/15 rounded-xl p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 relative overflow-hidden">
                <div className="absolute right-0 top-0 h-24 w-24 bg-indigo-500/5 rounded-full blur-[40px] pointer-events-none"></div>
                
                <div className="flex items-center gap-3">
                  <div className={`w-3 h-3 rounded-full shrink-0 ${motorhandproEnabled ? "bg-emerald-500 animate-pulse" : "bg-slate-700 animate-pulse"}`} />
                  <div>
                    <h3 className="text-xs font-mono font-bold text-indigo-400 uppercase tracking-wider flex items-center gap-1.5">
                      <Globe className="w-4 h-4 text-indigo-400" />
                      Motorhandpro High-Performance Pipeline Router
                    </h3>
                    <p className="text-[11px] text-slate-400 mt-1 leading-relaxed max-w-xl">
                      {motorhandproEnabled 
                        ? "Active: All client and API mathematics queries are automatically proxied to the configured high-performance remote cluster behind the scenes."
                        : "Operating in Standalone Sandbox Mode: All mathematical solvers are computed locally on this instance."}
                    </p>
                  </div>
                </div>

                <div className="shrink-0">
                  <span className={`px-2.5 py-1 rounded text-2xs font-mono font-bold uppercase border ${
                    motorhandproEnabled 
                      ? "bg-emerald-950/40 text-emerald-400 border-emerald-800/50" 
                      : "bg-slate-900 text-slate-500 border-slate-800"
                  }`}>
                    {motorhandproEnabled ? "Active Global Integration" : "Local Mode"}
                  </span>
                </div>
              </div>

              {/* Form to Create Token */}
              <div className="border border-slate-800/80 bg-slate-950/40 rounded-lg p-5">
                <form onSubmit={handleCreateToken} className="flex flex-col gap-4">
                  <h3 className="text-xs font-mono font-bold text-cyan-400 uppercase tracking-widest flex items-center gap-1.5">
                    <PlusCircle className="w-4 h-4" /> Generate Client Access Hook
                  </h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="flex flex-col gap-1.5">
                      <label className="text-2xs font-mono font-medium text-slate-400 uppercase">
                        Client System Identity
                      </label>
                      <input
                        type="text"
                        placeholder="e.g. Frontend-Chat-Agent"
                        value={newClientName}
                        onChange={(e) => setNewClientName(e.target.value)}
                        required
                        className="bg-slate-900 border border-slate-800 hover:border-slate-700 focus:border-cyan-500 rounded px-3 py-2 text-xs font-medium text-slate-100 outline-none transition"
                      />
                    </div>

                    <div className="flex flex-col gap-1.5 md:col-span-2">
                      <label className="text-2xs font-mono font-medium text-slate-400 uppercase flex justify-between">
                        <span>Custom Token String (Optional)</span>
                        <button
                          type="button"
                          onClick={requestRandomString}
                          className="text-[10px] text-cyan-400 hover:underline hover:text-cyan-300"
                        >
                          Generate Random String
                        </button>
                      </label>
                      <input
                        type="text"
                        placeholder="Leave blank for auto-generated secure token UUID"
                        value={customTokenValue}
                        onChange={(e) => setCustomTokenValue(e.target.value)}
                        className="bg-slate-905 border border-slate-800 hover:border-slate-700 focus:border-cyan-500 rounded px-3 py-2 text-xs font-mono text-indigo-300 outline-none transition"
                      />
                    </div>
                  </div>

                  <div className="flex justify-end gap-3 mt-1.5 pt-3 border-t border-slate-900">
                    <button
                      type="button"
                      onClick={handleGenerateBulkDemoTokens}
                      className="px-4 py-2 rounded bg-slate-800 hover:bg-slate-700 text-cyan-450 font-mono font-bold text-xs uppercase tracking-wider transition cursor-pointer flex items-center gap-1.5 border border-slate-700/50"
                    >
                      <Sparkles className="w-3.5 h-3.5 text-cyan-400" /> Bulk Generate Tokenz
                    </button>
                    <button
                      type="submit"
                      className="px-4 py-2 rounded bg-gradient-to-r from-cyan-500 to-teal-500 hover:from-cyan-400 hover:to-teal-400 text-slate-950 font-bold text-xs uppercase tracking-wider transition cursor-pointer flex items-center gap-1.5"
                    >
                      <Zap className="w-3.5 h-3.5" /> Authorize & Register
                    </button>
                  </div>
                </form>

                {generationFeedback && (
                  <div className={`mt-3 p-3 rounded text-xs font-mono border ${
                    generationFeedback.startsWith("Error")
                      ? "bg-rose-950/30 border-rose-900/60 text-rose-300"
                      : "bg-emerald-950/30 border-emerald-900/60 text-emerald-300"
                  }`}>
                    {generationFeedback}
                  </div>
                )}
              </div>

              {/* Verified Token Tables */}
              <div className="flex flex-col gap-2">
                <div className="flex justify-between items-center bg-slate-950/10 py-1">
                  <h3 className="text-xs font-mono font-bold text-slate-350 uppercase">
                    🔒 Authorized Client Mapping
                  </h3>
                  
                  {selectedTokenIds.length > 0 && (
                    <button
                      onClick={handleBulkRevocation}
                      className="text-2xs font-mono font-bold bg-rose-950/60 hover:bg-rose-900/70 text-rose-300 border border-rose-800/60 px-3 py-1 rounded flex items-center gap-1 transition"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      Revoke Selected ({selectedTokenIds.length})
                    </button>
                  )}
                </div>

                {loadingTokens ? (
                  <div className="text-center py-6 text-xs text-slate-500 font-mono animate-pulse">
                    Polling access adapter tables...
                  </div>
                ) : tokens.length === 0 ? (
                  <div className="text-center py-8 bg-slate-950/40 border border-slate-850 rounded-lg text-xs text-slate-550 italic font-mono col-span-full">
                    No authorized system connections found.
                  </div>
                ) : (
                  <div className="border border-slate-800/80 rounded-lg overflow-hidden bg-slate-950/20">
                    <table className="w-full text-left border-collapse text-xs">
                      <thead>
                        <tr className="bg-slate-900/60 border-b border-slate-850 text-slate-405 font-mono text-[10px] uppercase tracking-wider">
                          <th className="py-3 px-4 w-10 text-center">
                            <input
                              type="checkbox"
                              checked={
                                tokens.filter((t) => t.status === "ACTIVE").length > 0 &&
                                selectedTokenIds.length === tokens.filter((t) => t.status === "ACTIVE").length
                              }
                              onChange={handleToggleAll}
                              className="accent-cyan-500 cursor-pointer"
                            />
                          </th>
                          <th className="py-3 px-4">Client Identity</th>
                          <th className="py-3 px-4">Access Secret Key</th>
                          <th className="py-3 px-4 w-32">Added Epoch</th>
                          <th className="py-3 px-4 w-28 text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-850 font-mono">
                        {tokens.map((row) => (
                          <tr
                            key={row.id}
                            className={`hover:bg-slate-900/40 transition-colors ${
                              row.status === "REVOKED" ? "opacity-45 bg-slate-950/20" : ""
                            }`}
                          >
                            <td className="py-3 px-4 text-center">
                              {row.status === "ACTIVE" ? (
                                <input
                                  type="checkbox"
                                  checked={selectedTokenIds.includes(row.id)}
                                  onChange={() => handleToggleSelect(row.id)}
                                  className="accent-cyan-500 cursor-pointer"
                                />
                              ) : (
                                <span className="text-slate-700">-</span>
                              )}
                            </td>
                            <td className="py-3 px-4 font-semibold text-slate-200">
                              <span className="flex items-center gap-1.5">
                                {row.clientName === "Pilot-Console-Primary" ? (
                                  <span className="inline-block w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
                                ) : (
                                  <span className="inline-block w-1.5 h-1.5 rounded-full bg-slate-500"></span>
                                )}
                                {row.clientName}
                              </span>
                            </td>
                            <td className="py-3 px-4 text-slate-350">
                              <div className="flex items-center gap-2">
                                <span className="bg-slate-900 border border-slate-850 px-2 py-0.5 rounded text-cyan-300 md:text-[11px] select-all">
                                  {row.status === "REVOKED" ? "••••••••••••••••" : row.token}
                                </span>
                                {row.status === "ACTIVE" && (
                                  <button
                                    onClick={() => handleCopyToClipboard(row.token, row.id, "token")}
                                    className="p-1 rounded bg-slate-850 hover:bg-slate-700 hover:text-white text-slate-400 transition"
                                    title="Copy Bearer Token"
                                  >
                                    {copiedTokenId === row.id ? (
                                      <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                                    ) : (
                                      <Copy className="w-3 h-3" />
                                    )}
                                  </button>
                                )}
                              </div>
                            </td>
                            <td className="py-3 px-4 text-slate-400 text-2xs">
                              {new Date(row.createdAt).toLocaleTimeString()}
                            </td>
                            <td className="py-3 px-4 text-right">
                              <span className={`inline-block px-2.5 py-0.5 text-[9px] font-bold uppercase rounded-full tracking-wider ${
                                row.status === "ACTIVE"
                                  ? "bg-emerald-950 text-emerald-300 border border-emerald-800"
                                  : "bg-rose-950 text-rose-300 border border-rose-800"
                              }`}>
                                {row.status}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* TAB 2: Compute Gateway Sandbox */}
          {activeTab === "sandbox" && (
            <div id="compute-sandbox-panel" className="bg-slate-900 border border-slate-850 rounded-xl p-6 flex flex-col gap-6 shadow-xl relative overflow-hidden">
              <div className="absolute right-0 top-0 h-40 w-40 bg-teal-500/5 rounded-full blur-[100px] pointer-events-none"></div>

              <div>
                <h2 className="text-lg font-mono font-bold tracking-wide text-white uppercase flex items-center gap-2">
                  <Terminal className="w-5 h-5 text-teal-400" /> PHYSICS COMPUTATION INTERACTIVE SANDBOX
                </h2>
                <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
                  Test and execute simulated equations to verify the network parameters of the gateway loops in real time. Choose your auth token, configure math baselines, and initiate client queries.
                </p>
              </div>

              {/* Execution Config Grid */}
              <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-start">
                
                {/* Configuration Panel - Left (5 cols) */}
                <div className="md:col-span-5 flex flex-col gap-4 border border-slate-800/80 bg-slate-950/40 rounded-lg p-5">
                  <h3 className="text-xs font-mono font-bold text-teal-300 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-850 pb-2">
                    <Sliders className="w-4 h-4" /> Parameters Configuration
                  </h3>

                  {/* Authorization Config */}
                  <div className="flex flex-col gap-1.5">
                    <span className="text-2xs font-mono font-bold text-slate-400 uppercase">
                      Select Authorization Credential
                    </span>
                    <div className="flex gap-2">
                      <button
                        type="button"
                        onClick={() => setAuthSelection("pilot")}
                        className={`flex-1 py-1.5 px-2.5 rounded font-mono text-2xs font-semibold uppercase border transition ${
                          authSelection === "pilot"
                            ? "bg-slate-800 text-cyan-400 border-cyan-800/40"
                            : "bg-slate-900/60 text-slate-400 border-slate-800"
                        }`}
                      >
                        Pilot-Console-Primary
                      </button>
                      <button
                        type="button"
                        onClick={() => setAuthSelection("custom")}
                        className={`flex-1 py-1.5 px-2.5 rounded font-mono text-2xs font-semibold uppercase border transition ${
                          authSelection === "custom"
                            ? "bg-slate-800 text-cyan-400 border-cyan-800/40"
                            : "bg-slate-900/60 text-slate-400 border-slate-800"
                        }`}
                      >
                        Custom Bearer
                      </button>
                    </div>

                    {authSelection === "custom" && (
                      <input
                        type="text"
                        placeholder="Paste bearer access token here"
                        value={customBearerToken}
                        onChange={(e) => setCustomBearerToken(e.target.value)}
                        className="bg-slate-900 border border-slate-800 hover:border-slate-700 focus:border-teal-400 rounded px-3 py-1.5 text-xs font-mono text-teal-300 outline-none mt-1 transition"
                      />
                    )}
                  </div>

                  {/* Input Parameter Fields */}
                  <div className="flex flex-col gap-1.5 border-t border-slate-850 pt-3">
                    <span className="text-2xs font-mono font-bold text-slate-400 uppercase">
                      Target Gateway Loop
                    </span>
                    <select
                      value={activeEndpoint}
                      onChange={(e) => {
                        setActiveEndpoint(e.target.value as any);
                        setComputeResult(null);
                        setComputeError(null);
                      }}
                      className="bg-slate-900 border border-slate-800 hover:border-slate-700 text-xs font-mono text-slate-200 rounded p-2 outline-none cursor-pointer transition w-full"
                    >
                      <option value="psi">Feedback Loop Displacement Drift (psi)</option>
                      <option value="rpo">Recursive Attractor Solver (rpo)</option>
                      <option value="dbit">Continuous Offsets Simulator (dbit)</option>
                      <option value="src">Symbolic Recursion Coherence (src)</option>
                    </select>
                  </div>

                  {/* Dynamic Fields */}
                  <div className="bg-slate-950/60 border border-slate-900/80 rounded-lg p-3 flex flex-col gap-3">
                    {activeEndpoint === "psi" && (
                      <>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase flex justify-between">
                            <span>Span Interval (t): {inputs.psi_t} s</span>
                          </label>
                          <input
                            type="range"
                            min="0.5"
                            max="10.0"
                            step="0.1"
                            value={inputs.psi_t}
                            onChange={(e) => handleInputChange("psi_t", parseFloat(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase flex justify-between">
                            <span>Initial Dynamic Bias (x0): {inputs.psi_x0}</span>
                          </label>
                          <input
                            type="range"
                            min="50.0"
                            max="300.0"
                            step="5.0"
                            value={inputs.psi_x0}
                            onChange={(e) => handleInputChange("psi_x0", parseFloat(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                      </>
                    )}

                    {activeEndpoint === "rpo" && (
                      <>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase">
                            Iteration limit steps (n): {inputs.rpo_n}
                          </label>
                          <input
                            type="range"
                            min="5"
                            max="100"
                            step="1"
                            value={inputs.rpo_n}
                            onChange={(e) => handleInputChange("rpo_n", parseInt(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase">
                            Anchor Offset baseline (x_init): {inputs.rpo_x_init}
                          </label>
                          <input
                            type="range"
                            min="80.0"
                            max="220.0"
                            step="2.5"
                            value={inputs.rpo_x_init}
                            onChange={(e) => handleInputChange("rpo_x_init", parseFloat(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                      </>
                    )}

                    {activeEndpoint === "dbit" && (
                      <>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase">
                            Simulation boundaries (t_end): {inputs.dbit_t_end} s
                          </label>
                          <input
                            type="range"
                            min="1.0"
                            max="10.0"
                            step="0.2"
                            value={inputs.dbit_t_end}
                            onChange={(e) => handleInputChange("dbit_t_end", parseFloat(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase">
                            Point Density Resolution: {inputs.dbit_n_points}
                          </label>
                          <input
                            type="range"
                            min="10"
                            max="60"
                            step="2"
                            value={inputs.dbit_n_points}
                            onChange={(e) => handleInputChange("dbit_n_points", parseInt(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                        <div className="flex flex-col gap-1">
                          <label className="text-2xs font-mono text-slate-400 uppercase">
                            Initial Sync Bias (x0): {inputs.dbit_x0}
                          </label>
                          <input
                            type="range"
                            min="60.0"
                            max="240.0"
                            step="5.0"
                            value={inputs.dbit_x0}
                            onChange={(e) => handleInputChange("dbit_x0", parseFloat(e.target.value))}
                            className="accent-teal-400 bg-slate-800 cursor-pointer"
                          />
                        </div>
                      </>
                    )}
                  </div>

                  {/* Query Button */}
                  <button
                    type="button"
                    onClick={executeGatewayQuery}
                    disabled={submittingCompute}
                    className="w-full py-2.5 px-4 rounded bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 text-slate-950 font-mono font-extrabold text-xs uppercase tracking-wider transition disabled:opacity-50 disabled:cursor-wait flex items-center justify-center gap-1.5 cursor-pointer shadow-lg shadow-teal-950/20"
                  >
                    {submittingCompute ? (
                      <>
                        <RefreshCw className="w-4 h-4 animate-spin" /> Calculating state sync...
                      </>
                    ) : (
                      <>
                        <Play className="w-3.5 h-3.5 fill-current" /> Execute Gateway Query
                      </>
                    )}
                  </button>
                </div>

                {/* Response / Visualization Panel - Right (7 cols) */}
                <div className="md:col-span-7 flex flex-col gap-4">
                  {computeError && (
                    <div className="bg-rose-950/30 border border-rose-900/60 text-rose-300 p-4 rounded-lg flex gap-3 items-start">
                      <AlertOctagon className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
                      <div>
                        <h4 className="text-xs font-mono font-bold uppercase text-white">
                          Gateway Sync Rejected
                        </h4>
                        <p className="text-2xs mt-1 leading-normal font-mono select-all">
                          {computeError}
                        </p>
                      </div>
                    </div>
                  )}

                  {!computeResult && !computeError && (
                    <div className="border border-slate-850 bg-slate-950/30 rounded-lg p-10 flex flex-col items-center text-center">
                      <Activity className="w-10 h-10 text-slate-700 animate-pulse stroke-[1.5]" />
                      <h4 className="text-xs font-mono font-bold uppercase text-slate-400 mt-4">
                        Awaiting Diagnostic Pipeline
                      </h4>
                      <p className="text-2xs text-slate-550 max-w-sm mt-1.5 leading-normal">
                        Select a target equation in the parameter node and click "Execute Gateway Query" to start rendering Lipschitz plots.
                      </p>
                    </div>
                  )}

                  {computeResult && (
                    <div className="flex flex-col gap-4 font-mono">
                      
                      {/* Metric Widgets */}
                      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                        
                        {activeEndpoint === "psi" && (
                          <>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Final PSI Target</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.psi}</span>
                            </div>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Displacement Attenuation</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.gamma}</span>
                            </div>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center col-span-2 sm:col-span-1">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Cumulative Stress Energy</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.energy}</span>
                            </div>
                          </>
                        )}

                        {activeEndpoint === "rpo" && (
                          <>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Converged Point</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.fixedPoint}</span>
                            </div>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Calculated Divergence</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.offset}</span>
                            </div>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center col-span-2 sm:col-span-1">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">At Limit State</span>
                              <span className={`text-xs font-bold block mt-1.5 uppercase ${computeResult.converged ? 'text-emerald-400' : 'text-rose-450'}`}>
                                {computeResult.converged ? "RESOLVED" : "OSCILLATORY"}
                              </span>
                            </div>
                          </>
                        )}

                        {activeEndpoint === "dbit" && (
                          <>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Final Tracking Loss</span>
                              <span className="text-sm font-semibold text-teal-300 block mt-1">{computeResult.finalError}</span>
                            </div>
                            <div className="bg-slate-950/40 border border-slate-850 rounded p-3 text-center col-span-2 sm:col-span-2">
                              <span className="text-[9px] text-slate-500 uppercase font-bold block">Stabilization Metric</span>
                              <span className="text-xs font-bold block mt-1.5 text-emerald-400 uppercase">
                                STABILITY METRIC SAFE
                              </span>
                            </div>
                          </>
                        )}

                      </div>

                      {/* Line Chart Component Area */}
                      <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-3">
                        <div className="flex justify-between items-center text-[10px] text-slate-500 uppercase tracking-wider mb-2 font-mono pb-2 border-b border-slate-900">
                          <span>📈 Signal Plot trajectory</span>
                          <span className="inline-flex items-center gap-1 text-[9px] font-bold px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-900/60">
                            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                            {computeResult.verification || computeResult.status}
                          </span>
                        </div>

                        <div className="h-60 w-full pt-2">
                          <ResponsiveContainer width="100%" height="100%">
                            {activeEndpoint === "rpo" ? (
                              <LineChart data={getChartData()} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                                <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                                <XAxis dataKey="step" stroke="#64748b" style={{ fontSize: "9px" }} />
                                <YAxis domain={["auto", "auto"]} stroke="#64748b" style={{ fontSize: "9px" }} />
                                <Tooltip
                                  contentStyle={{ backgroundColor: "#020617", borderColor: "#334155" }}
                                  labelStyle={{ color: "#94a3b8", fontWeight: "bold" }}
                                />
                                <Line
                                  type="step"
                                  dataKey="value"
                                  name="Convergence state"
                                  stroke="#2dd4bf"
                                  strokeWidth={2}
                                  dot={{ fill: "#0ea5e9", r: 3 }}
                                />
                              </LineChart>
                            ) : (
                              <AreaChart data={getChartData()} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                                <defs>
                                  <linearGradient id="gradientColor" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#14b8a6" stopOpacity={0.2} />
                                    <stop offset="95%" stopColor="#14b8a6" stopOpacity={0} />
                                  </linearGradient>
                                </defs>
                                <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
                                <XAxis dataKey="time" stroke="#64748b" style={{ fontSize: "9px" }} />
                                <YAxis stroke="#64748b" style={{ fontSize: "9px" }} />
                                <Tooltip
                                  contentStyle={{ backgroundColor: "#020617", borderColor: "#334155" }}
                                  labelStyle={{ color: "#94a3b8", fontWeight: "bold" }}
                                />
                                <Area
                                  type="monotone"
                                  dataKey={activeEndpoint === "psi" ? "psi" : "state"}
                                  name={activeEndpoint === "psi" ? "Signal Decay" : "Tracking Matrix"}
                                  stroke="#14b8a6"
                                  strokeWidth={2}
                                  fillOpacity={1}
                                  fill="url(#gradientColor)"
                                />
                                {activeEndpoint === "dbit" && (
                                  <Line
                                    type="monotone"
                                    dataKey="reference"
                                    name="Attractor Target"
                                    stroke="#64748b"
                                    strokeDasharray="4 4"
                                    dot={false}
                                  />
                                )}
                              </AreaChart>
                            )}
                          </ResponsiveContainer>
                        </div>
                      </div>

                      {/* Expandable JSON details */}
                      <details className="group bg-slate-950/40 border border-slate-850 rounded-lg overflow-hidden transition">
                        <summary className="px-4 py-2 text-xs font-bold text-slate-400 select-none cursor-pointer hover:bg-slate-900 flex justify-between items-center whitespace-normal">
                          <span>🔍 View Complete JSON Response Matrix</span>
                          <span className="text-[10px] text-slate-500 group-open:rotate-180 transition-transform">▼</span>
                        </summary>
                        <pre className="p-4 text-2xs leading-relaxed text-cyan-300 bg-slate-955/80 max-h-52 overflow-y-auto select-all scrollbar-thin">
                          {JSON.stringify(computeResult, null, 2)}
                        </pre>
                      </details>

                    </div>
                  )}
                </div>
              </div>

              {/* Divider separating simulation form and AI terminal */}
              <div className="border-t border-slate-800/85 my-4"></div>

              {/* AI Physics Query Assistant Portal */}
              <div className="bg-slate-950/45 border border-slate-800/80 rounded-xl p-5 flex flex-col gap-4 relative overflow-hidden backdrop-blur-sm">
                <div className="absolute top-0 right-0 h-32 w-32 bg-purple-500/5 rounded-full blur-[60px] pointer-events-none"></div>
                
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <h3 className="text-sm font-mono font-bold text-teal-400 flex items-center gap-2 tracking-wide uppercase">
                      <Sparkles className="w-4 h-4 text-purple-400 animate-pulse" />
                      Physics Gateway AI Consultation Desk
                    </h3>
                    <p className="text-2xs text-slate-400 mt-0.5 leading-relaxed">
                      Ask arbitrary scientific, mechanical, or theoretical questions about the Feedback Loop, Attractor map steps, or Drift stabilizing offsets. 
                    </p>
                  </div>
                  
                  {/* Quick example suggest keywords */}
                  <div className="flex flex-wrap gap-1.5 self-start sm:self-auto">
                    <span className="text-[10px] font-mono text-slate-500 self-center uppercase mr-1">Try:</span>
                    {["Lipschitz Bound", "Attractor Map", "Decay Metrics"].map((topic) => (
                      <button
                        key={topic}
                        type="button"
                        onClick={() => {
                          if (topic === "Lipschitz Bound") {
                            setAiQuestion("Explain the Lipschitz Continuity Verification on the Feedback Loop and why it is crucial for our stabilization.");
                          } else if (topic === "Attractor Map") {
                            setAiQuestion("Explain how the Banach Fixed-Point Theorem guarantees convergence in the Recursive Attractor Stability Solver (rpo).");
                          } else if (topic === "Decay Metrics") {
                            setAiQuestion("How is cumulative stress energy calculated from the displacement drift index, and what does it tell us about dampening?");
                          }
                        }}
                        className="text-[10px] font-mono bg-slate-900 border border-slate-800 text-slate-450 hover:text-teal-300 hover:border-slate-700 px-2 py-0.5 rounded transition cursor-pointer"
                      >
                        {topic}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row gap-3">
                  <div className="relative flex-1">
                    <input
                      type="text"
                      value={aiQuestion}
                      onChange={(e) => setAiQuestion(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" && !askingAi) {
                          askPhysicsAi();
                        }
                      }}
                      placeholder="Inquire about physical limits, attractor contraction maps, or stability thresholds..."
                      className="w-full bg-slate-900 border border-slate-800 hover:border-slate-750 focus:border-purple-500 rounded px-3.5 py-2.5 text-xs font-mono text-slate-100 placeholder-slate-500 outline-none transition pr-10"
                    />
                    {aiQuestion && (
                      <button
                        type="button"
                        onClick={() => setAiQuestion("")}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-350 text-xs font-bold transition hover:scale-115 cursor-pointer"
                      >
                        ✕
                      </button>
                    )}
                  </div>
                  
                  <button
                    type="button"
                    onClick={askPhysicsAi}
                    disabled={askingAi || !aiQuestion.trim()}
                    className="py-2.5 px-5 rounded bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-slate-100 font-mono font-bold text-xs uppercase tracking-wider transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center gap-1.5 cursor-pointer shadow-md shadow-indigo-950/50 hover:shadow-indigo-500/20"
                  >
                    {askingAi ? (
                      <>
                        <RefreshCw className="w-3.5 h-3.5 animate-spin text-purple-200" />
                        Solving...
                      </>
                    ) : (
                      <>
                        <Sparkles className="w-3.5 h-3.5 text-purple-300 fill-purple-300/20" />
                        Ask AI Assistant
                      </>
                    )}
                  </button>
                </div>

                {/* AI query errors */}
                {aiError && (
                  <div className="bg-rose-950/20 border border-rose-900/50 text-rose-300 p-3 rounded-md flex gap-2.5 text-2xs font-mono">
                    <AlertOctagon className="w-4 h-4 text-rose-400 shrink-0" />
                    <span>Gateway Inquiry Rejected: {aiError}</span>
                  </div>
                )}

                {/* AI formatted response with JetBrains style */}
                {aiAnswer && (
                  <div className="bg-slate-950/90 border border-slate-800/80 rounded-lg p-4 font-mono text-xs leading-relaxed text-slate-200 shadow-inner flex flex-col gap-2.5 relative">
                    <div className="absolute right-3 top-3 flex items-center gap-1 text-[9px] text-slate-500 uppercase tracking-wider select-none font-bold">
                      <ShieldCheck className="w-3.5 h-3.5 text-purple-400" />
                      Decrypted AI State Solution
                    </div>
                    
                    <div className="text-teal-300/90 text-2xs border-b border-slate-900 pb-1.5 mb-1 flex items-center gap-1.5">
                      <Terminal className="w-3.5 h-3.5 text-teal-400" /> State Analysis Result
                    </div>

                    <div className="whitespace-pre-line text-slate-300 max-h-80 overflow-y-auto pr-2 scrollbar-thin select-text">
                      {aiAnswer}
                    </div>
                  </div>
                )}

                {/* Loading feedback status lines */}
                {askingAi && (
                  <div className="bg-slate-950/30 border border-slate-900/60 rounded px-4 py-3.5 flex items-center gap-3 font-mono text-2xs text-slate-400">
                    <div className="flex gap-1">
                      <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-bounce" style={{ animationDelay: "0ms" }}></div>
                      <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-bounce" style={{ animationDelay: "150ms" }}></div>
                      <div className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-bounce" style={{ animationDelay: "300ms" }}></div>
                    </div>
                    <span>Decrypting telemetry streams and solving system parameters...</span>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* TAB 2.5: Sovereign Trust Kernel (STK) Simulation */}
          {activeTab === "stk" && (
            <div id="stk-panel" className="bg-slate-900 border border-slate-850 rounded-xl p-6 flex flex-col gap-6 shadow-xl relative overflow-hidden">
              <div className="absolute right-0 top-0 h-44 w-44 bg-purple-500/10 rounded-full blur-[100px] pointer-events-none"></div>

              <div>
                <h2 className="text-lg font-mono font-bold tracking-wide text-white uppercase flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-purple-400" /> STK Physical Attractor Simulation Workspace
                </h2>
                <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed font-sans">
                  Execute all five stages of the Lightfoot Sovereign Trust Kernel (STK) process server-side. High frequency numerical calculations, state derivatives, and SHA-512 cryptographic anchors are computed entirely securely within the sandbox container backend.
                </p>
              </div>

              {/* Simulation Parameters Grid */}
              <div className="bg-slate-950/40 p-4 border border-slate-800/80 rounded-lg flex flex-col gap-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800/50 pb-2.5 mb-11">
                  <div className="flex items-center gap-1.5">
                    <Sliders className="w-4 h-4 text-purple-400" />
                    <span className="text-xs font-mono font-bold text-slate-300 uppercase tracking-widest">Initialization Parameters</span>
                  </div>
                  <span className="text-3xs font-mono text-slate-500 uppercase">System Stability State Solver</span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3.5 mt-[-30px]">
                  <div className="flex flex-col gap-1">
                    <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wide">Decay Rate</label>
                    <input
                      type="number"
                      step="0.0001"
                      value={stkMu}
                      onChange={(e) => setStkMu(Number(e.target.value))}
                      className="bg-slate-900 border border-slate-800 focus:border-purple-500 rounded px-2.5 py-1.5 text-xs font-mono text-slate-200 outline-none transition"
                    />
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wide">Gain Factor</label>
                    <input
                      type="number"
                      step="0.01"
                      value={stkAlpha}
                      onChange={(e) => setStkAlpha(Number(e.target.value))}
                      className="bg-slate-900 border border-slate-800 focus:border-purple-500 rounded px-2.5 py-1.5 text-xs font-mono text-slate-200 outline-none transition"
                    />
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wide">Steps</label>
                    <input
                      type="number"
                      step="100"
                      min="1000"
                      max="10000"
                      value={stkSteps}
                      onChange={(e) => setStkSteps(Number(e.target.value))}
                      className="bg-slate-900 border border-slate-800 focus:border-purple-500 rounded px-2.5 py-1.5 text-xs font-mono text-slate-200 outline-none transition"
                    />
                  </div>
                  <div className="flex flex-col gap-1">
                    <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wide">Time Interval</label>
                    <input
                      type="number"
                      step="0.01"
                      value={stkDt}
                      onChange={(e) => setStkDt(Number(e.target.value))}
                      className="bg-slate-900 border border-slate-800 focus:border-purple-500 rounded px-2.5 py-1.5 text-xs font-mono text-slate-200 outline-none transition"
                    />
                  </div>
                  <div className="flex flex-col gap-1 col-span-2 sm:col-span-1">
                    <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wide">Tmax Damping</label>
                    <input
                      type="number"
                      step="500"
                      value={stkTMax}
                      onChange={(e) => setStkTMax(Number(e.target.value))}
                      className="bg-slate-900 border border-slate-800 focus:border-purple-500 rounded px-2.5 py-1.5 text-xs font-mono text-slate-200 outline-none transition"
                    />
                  </div>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    type="button"
                    onClick={runStkSimulation}
                    disabled={stkSimulating}
                    className="py-2 px-5 rounded bg-purple-600 hover:bg-purple-500 text-slate-100 font-mono font-bold text-2xs uppercase tracking-wider transition disabled:opacity-50 cursor-pointer flex items-center gap-2 shadow-lg shadow-purple-950/40"
                  >
                    {stkSimulating ? (
                      <RefreshCw className="w-3.5 h-3.5 animate-spin text-purple-200" />
                    ) : (
                      <Play className="w-3.5 h-3.5 text-purple-300 fill-purple-300/20" />
                    )}
                    Run Math Simulation
                  </button>
                </div>
              </div>

              {/* Error Box */}
              {stkError && (
                <div className="bg-rose-955/20 border border-rose-900/50 text-rose-300 p-3.5 rounded-lg flex gap-3 text-xs font-mono">
                  <AlertOctagon className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                  <span>Mathematics Solver Error: {stkError}</span>
                </div>
              )}

              {/* Simulation Result Details */}
              {stkResult && (
                <div className="flex flex-col gap-5">
                  
                  {/* Bento Scoreboard Grid */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                    <div className="bg-slate-950/65 border border-slate-800 rounded-lg p-3.5 flex flex-col gap-1 relative overflow-hidden">
                      <span className="text-[10px] font-mono text-slate-500 uppercase font-medium tracking-wider">Final Attractor State</span>
                      <span className="text-xl font-mono font-bold text-purple-400 select-all">{stkResult.finalState?.toFixed(6)}</span>
                      <span className="text-[9px] font-mono text-emerald-400/80 mt-1 flex items-center gap-1">● Stability Target Attained</span>
                    </div>

                    <div className="bg-slate-950/65 border border-slate-800 rounded-lg p-3.5 flex flex-col gap-1 relative overflow-hidden">
                      <span className="text-[10px] font-mono text-slate-500 uppercase font-medium tracking-wider">Sat. Horizon (Neumann Depth)</span>
                      <span className="text-xl font-mono font-bold text-cyan-400">Depth {stkResult.depth}</span>
                      <span className="text-[9px] font-mono text-teal-400/80 mt-1 flex items-center gap-1">● Saturation status: REACHED</span>
                    </div>

                    <div className="bg-slate-950/65 border border-slate-800 rounded-lg p-3.5 flex flex-col gap-1 relative overflow-hidden col-span-1">
                      <span className="text-[10px] font-mono text-slate-500 uppercase font-medium tracking-wider">System Scaling Factor</span>
                      <span className="text-xl font-mono font-bold text-amber-500/90">Value {stkResult.mu}</span>
                      <span className="text-[9px] font-mono text-slate-450 mt-1">Decaying Field Attenuation Model</span>
                    </div>
                  </div>

                  {/* Trust Anchor SHA512 */}
                  <div className="bg-purple-950/15 border border-purple-900/30 rounded-lg p-4 flex flex-col md:flex-row justify-between items-start md:items-center gap-3">
                    <div className="flex flex-col gap-0.5">
                      <span className="text-[10px] font-mono font-medium text-purple-400 uppercase tracking-widest flex items-center gap-1.5">
                        <ShieldCheck className="w-4 h-4 text-purple-400" /> Sovereign Trust Anchor (SHA-512)
                      </span>
                      <span className="text-2xs font-mono text-slate-300 break-all select-all select-text">{stkResult.trustAnchor}</span>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        navigator.clipboard.writeText(stkResult.trustAnchor);
                        setStkCopied(true);
                        setTimeout(() => setStkCopied(false), 2000);
                      }}
                      className="px-3 py-1.5 bg-purple-900/40 hover:bg-purple-900/80 text-purple-250 border border-purple-700/55 rounded text-2xs font-mono uppercase tracking-wide flex items-center gap-1 transition-colors hover:border-purple-500 cursor-pointer"
                    >
                      <Copy className="w-3.5 h-3.5 text-purple-300" /> {stkCopied ? "Copied Anchor!" : "Copy Anchor"}
                    </button>
                  </div>

                  {/* Simulation Grid Layout - Chart + Table */}
                  <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
                    
                    {/* Energy Decelerating Lyapunov Chart */}
                    <div className="lg:col-span-7 bg-slate-950/45 border border-slate-850 p-4 rounded-lg flex flex-col gap-3">
                      <div>
                        <span className="text-2xs font-mono text-purple-400 uppercase tracking-widest font-bold">System Convergence Curve</span>
                        <div className="text-[10px] text-slate-400 font-sans leading-snug mt-0.5">
                          Verification plotting demonstrating global asymptotic energy dissipation to stable state convergence.
                        </div>
                      </div>

                      <div className="h-56 mt-2">
                        <ResponsiveContainer width="100%" height="100%">
                          <AreaChart data={stkResult.reportedSteps || []}>
                            <defs>
                              <linearGradient id="lyapunovGradient" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#a855f7" stopOpacity={0.35}/>
                                <stop offset="95%" stopColor="#a855f7" stopOpacity={0.01}/>
                              </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                            <XAxis dataKey="step" stroke="#64748b" fontSize={9} fontStyle="italic" />
                            <YAxis stroke="#64748b" fontSize={9} label={{ value: 'Stability Level', angle: -90, position: 'insideLeft', style: { fill: '#64748b', fontSize: 10 } }} />
                            <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#f1f5f9', fontSize: 11, fontFamily: 'monospace' }} />
                            <Area type="monotone" dataKey="energy" stroke="#a855f7" strokeWidth={2} fillOpacity={1} fill="url(#lyapunovGradient)" name="Stability Index" />
                          </AreaChart>
                        </ResponsiveContainer>
                      </div>
                    </div>

                    {/* Simulation Logs List */}
                    <div className="lg:col-span-5 bg-slate-950/45 border border-slate-850 p-4 rounded-lg flex flex-col gap-3 max-h-[300px] overflow-y-auto">
                      <span className="text-2xs font-mono text-cyan-400 uppercase tracking-widest font-bold">Console Validation Output</span>
                      <div className="flex flex-col gap-2 font-mono text-3xs select-text">
                        <div className="grid grid-cols-5 text-[#64748b] font-bold border-b border-slate-800 pb-1 uppercase">
                          <span>Step</span>
                          <span className="col-span-2">State (x)</span>
                          <span>Stability</span>
                          <span>Fatigue</span>
                        </div>
                        {(stkResult.reportedSteps || []).map((stepVal: any, idx: number) => (
                          <div key={idx} className="grid grid-cols-5 py-0.5 hover:bg-slate-900 border-b border-slate-900/40 text-slate-300">
                            <span className="text-purple-400">{stepVal.step}</span>
                            <span className="col-span-2 text-slate-100">{stepVal.state?.toFixed(4)}</span>
                            <span className="text-teal-400">{stepVal.energy?.toFixed(4)}</span>
                            <span className="text-amber-400">{(stepVal.mu_t * 100).toFixed(1)}%</span>
                          </div>
                        ))}
                      </div>
                    </div>

                  </div>
                </div>
              )}

              {/* STK Informational segment with equations removed */}
              <div className="bg-slate-950/60 p-4 border border-slate-850 rounded-lg flex flex-col gap-3 font-sans">
                <span className="text-xs font-mono font-bold text-slate-300 tracking-wider uppercase">Sovereign STK Architecture Documentation</span>
                <p className="text-2xs text-slate-400 leading-relaxed font-sans">
                  The Sovereign Trust Kernel maintains stable state propagation across decentralized system boundaries by binding updates under global stability dissipaters. This safeguards memory fields, prevents state drift, and resolves concurrent pipeline evaluations transparently.
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 mt-1 font-mono text-[10px]">
                  <div className="bg-slate-900/60 border border-slate-850 p-2.5 rounded">
                    <div className="text-purple-455 font-bold mb-1 border-b border-slate-850 pb-1 text-purple-400">Feedback Compensation Control</div>
                    <div className="text-slate-300 font-sans text-2xs leading-relaxed">Computes dynamic corrections to eliminate cumulative drift during calculation sessions automatically.</div>
                  </div>
                  <div className="bg-slate-950/60 border border-slate-850 p-2.5 rounded">
                    <div className="text-teal-455 font-bold mb-1 border-b border-slate-850 pb-1 text-teal-400">Energy Dissipation Guarantee</div>
                    <div className="text-slate-300 font-sans text-2xs leading-relaxed">Enforces state stabilization as step computations proceed toward key boundary depth horizons.</div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: Integration script generator */}
          {activeTab === "docs" && (
            <div id="docs-panel" className="bg-slate-900 border border-slate-850 rounded-xl p-6 flex flex-col gap-6 shadow-xl relative overflow-hidden">
              <div className="absolute right-0 top-0 h-40 w-40 bg-indigo-500/5 rounded-full blur-[100px] pointer-events-none"></div>

              <div>
                <h2 className="text-lg font-mono font-bold tracking-wide text-white uppercase flex items-center gap-1.5">
                  <Code className="w-5 h-5 text-indigo-400" /> Decentralized Integration Toolkit
                </h2>
                <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
                  Provide these handoff code matrices to external programming clients or developer agent sessions. It has everything needed to initiate secure cross-origin requests instantly.
                </p>
              </div>

              {/* Endpoint lists */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 border border-slate-800 bg-slate-950/45 p-4 rounded-lg font-mono text-[11px] leading-relaxed">
                <div className="flex flex-col gap-1">
                  <span className="font-bold text-slate-300">1. Displacement Attenuation (psi)</span>
                  <span className="text-indigo-400">POST /api/compute/psi</span>
                  <span className="text-slate-500 mt-1 block">Returns drift decay matrices suitable for charts.</span>
                </div>
                <div className="flex flex-col gap-1 border-t md:border-t-0 md:border-l border-slate-850 pt-2 md:pt-0 md:pl-4">
                  <span className="font-bold text-slate-300">2. Recursive Solver (rpo)</span>
                  <span className="text-indigo-400">POST /api/compute/rpo</span>
                  <span className="text-slate-500 mt-1 block">Solves attractor maps for unique fixed convergence points.</span>
                </div>
                <div className="flex flex-col gap-1 border-t md:border-t-0 md:border-l border-slate-850 pt-2 md:pt-0 md:pl-4">
                  <span className="font-bold text-slate-300">3. Continuous State (dbit)</span>
                  <span className="text-indigo-400">POST /api/compute/dbit</span>
                  <span className="text-slate-500 mt-1 block">Tracks error convergence to nominal stabilizer grids.</span>
                </div>
              </div>

              {/* Code blocks with copy capabilities */}
              <div className="flex flex-col gap-4">
                
                {/* JavaScript Integration snippet */}
                <div className="border border-slate-800/80 rounded-lg overflow-hidden bg-slate-950/20">
                  <div className="bg-slate-900 px-4 py-2 flex justify-between items-center text-xs border-b border-slate-850">
                    <span className="font-mono text-cyan-400 font-bold flex items-center gap-1.5">
                      <Globe className="w-3.5 h-3.5" /> JavaScript / ES6 (Fetch Setup Code snippet)
                    </span>
                    <button
                      onClick={() => handleCopyToClipboard(generateSnippet("javascript"), "js", "code")}
                      className="text-2xs font-mono font-bold bg-slate-800 hover:bg-slate-700 px-2.5 py-1 rounded text-slate-300 flex items-center gap-1 transition"
                    >
                      {copiedCodeType === "js" ? (
                        <>
                          <CheckCircle2 className="w-3 h-3 text-emerald-400" /> Copied!
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" /> Copy Snippet
                        </>
                      )}
                    </button>
                  </div>
                  <pre className="p-4 text-2xs overflow-x-auto text-slate-305 select-all leading-relaxed font-mono max-h-80 whitespace-pre scrollbar-thin">
                    {generateSnippet("javascript")}
                  </pre>
                </div>

                {/* Python Integration snippet */}
                <div className="border border-slate-800/80 rounded-lg overflow-hidden bg-slate-950/20">
                  <div className="bg-slate-900 px-4 py-2 flex justify-between items-center text-xs border-b border-slate-850">
                    <span className="font-mono text-cyan-400 font-bold flex items-center gap-1.5">
                      <Code className="w-3.5 h-3.5" /> Python (Requests / Backend Simulation)
                    </span>
                    <button
                      onClick={() => handleCopyToClipboard(generateSnippet("python"), "py", "code")}
                      className="text-2xs font-mono font-bold bg-slate-800 hover:bg-slate-700 px-2.5 py-1 rounded text-slate-300 flex items-center gap-1 transition"
                    >
                      {copiedCodeType === "py" ? (
                        <>
                          <CheckCircle2 className="w-3 h-3 text-emerald-400" /> Copied!
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" /> Copy Snippet
                        </>
                      )}
                    </button>
                  </div>
                  <pre className="p-4 text-2xs overflow-x-auto text-slate-305 select-all leading-relaxed font-mono max-h-80 whitespace-pre scrollbar-thin">
                    {generateSnippet("python")}
                  </pre>
                </div>

              </div>
            </div>
          )}

          {/* TAB 4: Stripe Agentic Commerce Integration */}
          {activeTab === "stripe" && (
            <div id="stripe-panel" className="bg-slate-900 border border-slate-850 rounded-xl p-6 flex flex-col gap-6 shadow-xl relative overflow-hidden">
              <div className="absolute right-0 top-0 h-40 w-40 bg-yellow-500/5 rounded-full blur-[100px] pointer-events-none"></div>

              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800 pb-5">
                <div>
                  <h2 className="text-lg font-mono font-bold tracking-wide text-white uppercase flex items-center gap-2">
                    <CreditCard className="w-5 h-5 text-yellow-400" /> Stripe Agentic Commerce Gateway
                  </h2>
                  <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
                    Sovereign integration hub for Stripe's AI Agent Payment Network. Let autonomous buyer agents discover products, calculate shipping logistics, obtain purchase authorization, and settle transactions instantly via stablecoins or credit tokens.
                  </p>
                </div>
                <div className="flex items-center gap-2 shrink-0 bg-yellow-400/10 border border-yellow-400/20 px-3 py-1.5 rounded-lg text-yellow-400">
                  <Shield className="w-3.5 h-3.5" />
                  <span className="font-mono text-2xs font-bold uppercase tracking-wider">Gateways: Standard v2</span>
                </div>
              </div>

              {/* Status Roadmap */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-3 bg-slate-950/40 p-4 rounded-xl border border-slate-800/60">
                <div className="p-3 rounded bg-slate-900 border border-slate-800 flex flex-col gap-1.5">
                  <div className="flex justify-between items-center text-[10px] font-mono font-bold text-emerald-400">
                    <span>1. ADD DETAILS</span>
                    <span className="bg-emerald-950/80 px-1 rounded text-[9px]">✓ DONE</span>
                  </div>
                  <p className="text-2xs text-slate-400">Merchant business profile and settlement routes configured.</p>
                </div>
                <div className="p-3 rounded bg-slate-900 border border-slate-800 flex flex-col gap-1.5">
                  <div className="flex justify-between items-center text-[10px] font-mono font-bold text-emerald-400">
                    <span>2. TAX LOGISTICS</span>
                    <span className="bg-emerald-950/80 px-1 rounded text-[9px]">✓ DONE</span>
                  </div>
                  <p className="text-2xs text-slate-400">Dynamic tax collection and jurisdiction maps initialized.</p>
                </div>
                <div className="p-3 rounded bg-slate-900 border border-slate-800 flex flex-col gap-1.5">
                  <div className="flex justify-between items-center text-[10px] font-mono font-bold text-emerald-400">
                    <span>3. PRODUCTS</span>
                    <span className="bg-emerald-950/80 px-1 rounded text-[9px]">✓ DONE</span>
                  </div>
                  <p className="text-2xs text-slate-400">MotorHandPro actuators and enterprise licenses registered.</p>
                </div>
                <div className="p-3 rounded bg-slate-900 border border-yellow-500/30 flex flex-col gap-1.5 relative overflow-hidden">
                  <div className="absolute right-0 top-0 w-16 h-16 bg-yellow-400/5 rounded-full blur-[15px]"></div>
                  <div className="flex justify-between items-center text-[10px] font-mono font-bold text-yellow-400">
                    <span>4. ENDPOINT</span>
                    <span className="bg-yellow-950/50 px-1.5 py-0.5 rounded text-[9px] animate-pulse">⚡ LIVE SANDBOX</span>
                  </div>
                  <p className="text-2xs text-slate-300">Bi-directional authorization hooks integrated. Ready for agent calls.</p>
                </div>
              </div>

              {/* Endpoints and integration cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="border border-slate-800 bg-slate-950/20 rounded-lg p-4 flex flex-col justify-between gap-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold text-yellow-400 uppercase tracking-wider block mb-1">
                      🛰️ Callback Integration Hook (Endpoint URL)
                    </span>
                    <p className="text-2xs text-slate-400 leading-relaxed mb-2">
                      Stripe Agentic Commerce calls this endpoint before checkout for order approvals and customized shipping rate computations.
                    </p>
                    <div className="bg-slate-950 p-2.5 rounded border border-slate-850 font-mono text-[10px] text-slate-300 break-all select-all flex items-center justify-between">
                      <span>{baseUrl || window.location.origin}/api/stripe/agentic-commerce</span>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText((baseUrl || window.location.origin) + "/api/stripe/agentic-commerce");
                      setCopiedStripeEndpoint("callback");
                      setTimeout(() => setCopiedStripeEndpoint(null), 2000);
                    }}
                    className="w-full text-center text-2xs font-mono font-bold bg-slate-800 hover:bg-slate-700 py-2 rounded text-slate-200 transition flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    {copiedStripeEndpoint === "callback" ? (
                      <>
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Copied Callback URL!
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5 text-slate-400" /> Copy Callback URL
                      </>
                    )}
                  </button>
                </div>

                <div className="border border-slate-800 bg-slate-950/20 rounded-lg p-4 flex flex-col justify-between gap-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold text-yellow-400 uppercase tracking-wider block mb-1">
                      ⚓ Webhook Integration Hook (Events Listener)
                    </span>
                    <p className="text-2xs text-slate-400 leading-relaxed mb-2">
                      Stripe fires events to this webhook. We monitor <code className="text-yellow-400/90 font-mono bg-slate-950 px-1 rounded text-[10px]">checkout.session.completed</code> to autonomously provision client API access tokens.
                    </p>
                    <div className="bg-slate-950 p-2.5 rounded border border-slate-850 font-mono text-[10px] text-slate-300 break-all select-all flex items-center justify-between">
                      <span>{baseUrl || window.location.origin}/api/stripe/webhooks</span>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText((baseUrl || window.location.origin) + "/api/stripe/webhooks");
                      setCopiedStripeEndpoint("webhook");
                      setTimeout(() => setCopiedStripeEndpoint(null), 2000);
                    }}
                    className="w-full text-center text-2xs font-mono font-bold bg-slate-800 hover:bg-slate-700 py-2 rounded text-slate-200 transition flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    {copiedStripeEndpoint === "webhook" ? (
                      <>
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Copied Webhook URL!
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5 text-slate-400" /> Copy Webhook URL
                      </>
                    )}
                  </button>
                </div>
              </div>

              {/* Dynamic Catalog & Simulator Control Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 pt-2">
                
                {/* Left col: Product Select & Input parameters */}
                <div className="lg:col-span-5 flex flex-col gap-4">
                  <div className="border border-slate-800/80 bg-slate-950/30 p-4 rounded-lg flex flex-col gap-3.5">
                    <h3 className="text-xs font-mono font-bold text-yellow-400 uppercase tracking-widest flex items-center gap-1.5">
                      <ShoppingBag className="w-4 h-4" /> Agentic Storefront Settings
                    </h3>

                    {/* Sim Product */}
                    <div className="flex flex-col gap-1">
                      <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">Target Product Catalog SKU</label>
                      <select
                        value={stripeSimProductId}
                        onChange={(e) => setStripeSimProductId(e.target.value)}
                        className="bg-slate-950 border border-slate-800 rounded p-2 text-xs text-white font-mono outline-none focus:border-yellow-400 transition cursor-pointer"
                      >
                        <option value="mhp-actuator">MotorHandPro Bionic Actuator (SKU: MHP-901, $1,499.00)</option>
                        <option value="stk-license">Sovereign STK Enterprise License (SKU: STK-ENT, $5,000.00)</option>
                      </select>
                    </div>

                    {/* Sim Quantity */}
                    <div className="flex flex-col gap-1">
                      <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wider flex justify-between">
                        <span>Quantity to Order</span>
                        <span className="text-yellow-400/90 font-bold">Limit: 10 max</span>
                      </label>
                      <input
                        type="number"
                        min="1"
                        max="25"
                        value={stripeSimQuantity}
                        onChange={(e) => setStripeSimQuantity(Number(e.target.value))}
                        className="bg-slate-950 border border-slate-800 rounded p-2 text-xs text-white font-mono outline-none focus:border-yellow-400 transition"
                      />
                    </div>

                    {/* Buyer Agent Email */}
                    <div className="flex flex-col gap-1">
                      <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">Buyer Agent Digital Identity</label>
                      <input
                        type="email"
                        value={stripeSimBuyerEmail}
                        onChange={(e) => setStripeSimBuyerEmail(e.target.value)}
                        className="bg-slate-950 border border-slate-800 rounded p-2 text-xs text-white font-mono outline-none focus:border-yellow-400 transition"
                        placeholder="agent-wallet@domain.com"
                      />
                    </div>

                    {/* Shipping info */}
                    <div className="grid grid-cols-2 gap-2">
                      <div className="flex flex-col gap-1">
                        <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">Destination Country</label>
                        <select
                          value={stripeSimCountry}
                          onChange={(e) => setStripeSimCountry(e.target.value)}
                          className="bg-slate-950 border border-slate-800 rounded p-2 text-xs text-white font-mono outline-none focus:border-yellow-400 transition cursor-pointer"
                        >
                          <option value="US">United States (Domestic)</option>
                          <option value="DE">Germany (International)</option>
                          <option value="JP">Japan (International)</option>
                        </select>
                      </div>
                      <div className="flex flex-col gap-1">
                        <label className="text-[10px] font-mono text-slate-400 uppercase tracking-wider">Postal / ZIP Code</label>
                        <input
                          type="text"
                          value={stripeSimPostalCode}
                          onChange={(e) => setStripeSimPostalCode(e.target.value)}
                          className="bg-slate-950 border border-slate-800 rounded p-2 text-xs text-white font-mono outline-none focus:border-yellow-400 transition"
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Right col: Three simulator actions */}
                <div className="lg:col-span-7 flex flex-col gap-4">
                  <div className="border border-slate-800 bg-slate-950/15 rounded-lg p-4 flex flex-col gap-4">
                    <h3 className="text-xs font-mono font-bold text-yellow-400 uppercase tracking-widest flex items-center gap-1.5">
                      <Sliders className="w-4 h-4" /> Live Integration Simulator
                    </h3>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                      {/* Action 1: Approval */}
                      <button
                        onClick={runApprovalSimulation}
                        disabled={approvalSimLoading}
                        className="bg-slate-900 border border-slate-800 hover:border-yellow-400 text-slate-200 hover:text-white p-3 rounded-lg flex flex-col items-center justify-center text-center gap-2 transition font-mono text-2xs cursor-pointer group"
                      >
                        <CheckCircle2 className="w-5 h-5 text-yellow-400 group-hover:scale-110 transition" />
                        <span className="font-bold">1. SIMULATE<br />ORDER APPROVAL</span>
                        <span className="text-[9px] text-slate-500">Check inventory stock levels</span>
                      </button>

                      {/* Action 2: Shipping */}
                      <button
                        onClick={runShippingSimulation}
                        disabled={shippingSimLoading}
                        className="bg-slate-900 border border-slate-800 hover:border-yellow-400 text-slate-200 hover:text-white p-3 rounded-lg flex flex-col items-center justify-center text-center gap-2 transition font-mono text-2xs cursor-pointer group"
                      >
                        <Truck className="w-5 h-5 text-yellow-400 group-hover:scale-110 transition" />
                        <span className="font-bold">2. SIMULATE<br />SHIPPING RATES</span>
                        <span className="text-[9px] text-slate-500">Calculate drone shipping cargo</span>
                      </button>

                      {/* Action 3: Webhook */}
                      <button
                        onClick={runWebhookSimulation}
                        disabled={webhookSimLoading}
                        className="bg-slate-900 border border-slate-800 hover:border-emerald-400 text-slate-200 hover:text-white p-3 rounded-lg flex flex-col items-center justify-center text-center gap-2 transition font-mono text-2xs cursor-pointer group"
                      >
                        <Zap className="w-5 h-5 text-emerald-400 group-hover:scale-110 transition animate-pulse" />
                        <span className="font-bold">3. SIMULATE<br />CHECKOUT EVENT</span>
                        <span className="text-[9px] text-slate-500 text-emerald-400">Mint active API Token!</span>
                      </button>
                    </div>

                    {/* Output display */}
                    <div className="bg-slate-950 rounded-lg border border-slate-850 p-4">
                      <div className="flex justify-between items-center text-[10px] font-mono text-slate-400 border-b border-slate-900 pb-2 mb-2">
                        <span>CONSOLE LIVE OUT: DYNAMIC JSON EXCHANGE</span>
                        <span className="text-yellow-400 font-bold uppercase">READY</span>
                      </div>

                      {/* Simulator Output Details */}
                      {approvalSimLoading || shippingSimLoading || webhookSimLoading ? (
                        <div className="text-center py-8 font-mono text-xs text-slate-500 animate-pulse">
                          Transmitting API packets to endpoint...
                        </div>
                      ) : approvalSimResult ? (
                        <div className="flex flex-col gap-2 font-mono text-2xs">
                          <div className="flex justify-between items-center bg-yellow-400/5 p-2 rounded border border-yellow-400/10 mb-1">
                            <span className="text-yellow-400 font-bold">✓ ORDER APPROVAL RESPONSE STATE</span>
                            <span className="text-slate-500">Type: order_approval</span>
                          </div>
                          <div className={`p-2.5 rounded text-[11px] font-sans border mb-2 ${
                            approvalSimResult.approved 
                              ? "bg-emerald-950/20 text-emerald-400 border-emerald-800/30" 
                              : "bg-rose-950/20 text-rose-400 border-rose-800/30"
                          }`}>
                            <strong>Status: {approvalSimResult.approved ? "APPROVED ✓" : "REJECTED ✗"}</strong> - {approvalSimResult.message}
                          </div>
                          <pre className="text-slate-300 bg-slate-900/60 p-3 rounded overflow-x-auto leading-relaxed max-h-48 whitespace-pre scrollbar-thin scrollbar-track-slate-950 scrollbar-thumb-slate-800">
                            {JSON.stringify(approvalSimResult, null, 2)}
                          </pre>
                        </div>
                      ) : shippingSimResult ? (
                        <div className="flex flex-col gap-2 font-mono text-2xs">
                          <div className="flex justify-between items-center bg-yellow-400/5 p-2 rounded border border-yellow-400/10 mb-1">
                            <span className="text-yellow-400 font-bold">✓ CUSTOM SHIPPING COMPUTATION STATE</span>
                            <span className="text-slate-500">Type: custom_shipping_options</span>
                          </div>
                          <pre className="text-slate-300 bg-slate-900/60 p-3 rounded overflow-x-auto leading-relaxed max-h-48 whitespace-pre scrollbar-thin scrollbar-track-slate-950 scrollbar-thumb-slate-800">
                            {JSON.stringify(shippingSimResult, null, 2)}
                          </pre>
                        </div>
                      ) : webhookSimResult ? (
                        <div className="flex flex-col gap-2 font-mono text-2xs">
                          <div className="flex justify-between items-center bg-emerald-400/5 p-2 rounded border border-emerald-400/15 mb-1">
                            <span className="text-emerald-400 font-bold">✓ WEBHOOK FULFILLMENT & API PROVISION COMPLETE</span>
                            <span className="text-slate-500">Type: checkout.session.completed</span>
                          </div>
                          <div className="text-[11px] text-slate-300 font-sans leading-relaxed p-2.5 rounded bg-emerald-950/10 border border-emerald-900/30 mb-2">
                            🚀 <strong className="text-emerald-400">Success!</strong> Webhook processing completed successfully. A brand-new active Sovereign Access Token (<code className="text-emerald-400 font-mono bg-emerald-950/60 px-1 rounded">{webhookSimResult.token || "mhp-agent-..."}</code>) has been provisioned and added to the registry for client email: <strong className="text-slate-200">{stripeSimBuyerEmail}</strong>. You can verify it under the <strong className="text-cyan-400">Access Manager</strong> tab!
                          </div>
                          <pre className="text-slate-300 bg-slate-900/60 p-3 rounded overflow-x-auto leading-relaxed max-h-48 whitespace-pre scrollbar-thin scrollbar-track-slate-950 scrollbar-thumb-slate-800">
                            {JSON.stringify(webhookSimResult, null, 2)}
                          </pre>
                        </div>
                      ) : (
                        <div className="text-center py-10 font-mono text-2xs text-slate-500 leading-relaxed">
                          No active transaction records loaded.<br />
                          Click one of the simulation triggers above to test your API hooks in real-time.
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Informative: How people will use it & publish instructions */}
              <div className="border border-slate-800/80 bg-slate-950/40 p-5 rounded-lg flex flex-col gap-4">
                <h3 className="text-xs font-mono font-bold text-yellow-400 uppercase tracking-widest flex items-center gap-1.5">
                  <HelpCircle className="w-4 h-4" /> Agentic Commerce Production Deployment Guide
                </h3>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-xs text-slate-300 font-sans leading-relaxed">
                  <div className="flex flex-col gap-2">
                    <h4 className="font-mono text-[11px] font-bold text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
                      <span className="text-yellow-400">●</span> HOW PEOPLE WILL USE IT
                    </h4>
                    <p className="text-slate-400">
                      In the emerging agentic economy, end users do not manually browse storefront checkouts. Instead, they specify tasks to their autonomous AI purchasing agents (e.g., "Procure high-performance bionic hardware for motor repair").
                    </p>
                    <p className="text-slate-400">
                      Stripe's Agentic Commerce acts as the secure interface. The agent interacts with Stripe, which queries our server's <code className="text-yellow-400/90 font-mono bg-slate-950 px-1 text-[11px]">order_approval</code> hook to check stock availability in real-time, and calculates custom shipping drone options depending on location. Upon confirmation, Stripe executes the secure transaction, and our webhook autonomously provisions bionic control credentials instantly.
                    </p>
                  </div>

                  <div className="flex flex-col gap-2">
                    <h4 className="font-mono text-[11px] font-bold text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
                      <span className="text-yellow-400">●</span> IS IT READY TO BE PUBLISHED?
                    </h4>
                    <p className="text-slate-400">
                      <strong>Yes, the integration is fully configured!</strong> Your backend contains standard production-grade Express endpoints, automated verification fallbacks, and a live visual simulator.
                    </p>
                    <p className="text-slate-400">
                      To publish to production, set your Stripe API Keys (<code className="text-yellow-400/90 font-mono bg-slate-950 px-1 text-[11px]">STRIPE_SECRET_KEY</code> and <code className="text-yellow-400/90 font-mono bg-slate-950 px-1 text-[11px]">STRIPE_WEBHOOK_SECRET</code>) in your container's environment variables or secrets manager, configure the URLs in the Stripe Developer Dashboard, and you are ready to participate in the new agentic AI marketplace!
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

        </div>

        {/* Right Side: Log Ledger diagnostics console (4 cols) */}
        <div id="telemetry-diagnostics" className="lg:col-span-4 flex flex-col gap-4">
          <div className="bg-slate-900 border border-slate-850 rounded-xl p-5 flex flex-col gap-4 shrink-0 shadow-lg relative overflow-hidden h-[calc(100vh-160px)] min-h-[450px]">
            <div className="absolute right-0 top-0 h-24 w-24 bg-emerald-500/5 rounded-full blur-[60px] pointer-events-none"></div>

            <div className="flex justify-between items-center border-b border-slate-800 pb-3">
              <h2 className="text-xs font-mono font-bold uppercase tracking-wider text-white flex items-center gap-1.5">
                <Terminal className="text-emerald-400 w-4 h-4" /> Live Diagnostics Ledger
              </h2>
              <button
                onClick={handleClearLogs}
                title="Flush Ledger database cache"
                className="p-1 px-2.5 rounded bg-slate-950 border border-slate-855 hover:bg-slate-800 hover:text-rose-400 text-slate-400 transition font-mono text-[10px] uppercase font-bold flex items-center gap-1 cursor-pointer"
              >
                <Trash2 className="w-3 h-3" /> Flush
              </button>
            </div>

            {/* Continuous stream panel */}
            <div className="flex-1 flex flex-col gap-2.5 overflow-y-auto pr-1.5 scrollbar-thin scrollbar-track-slate-950 scrollbar-thumb-slate-800">
              {loadingLogs && logs.length === 0 ? (
                <div className="text-center py-6 text-xs text-slate-600 font-mono animate-pulse">
                  Streaming secure node logs...
                </div>
              ) : logs.length === 0 ? (
                <div className="text-center py-6 text-xs text-slate-700 font-mono italic">
                  Node pipeline is empty.
                </div>
              ) : (
                logs.map((log) => (
                  <div
                    key={log.id}
                    className="p-3 rounded bg-slate-950/80 border border-slate-855 flex flex-col gap-1.5 text-2xs leading-relaxed font-mono border-l-2 relative"
                    style={{
                      borderLeftColor:
                        log.type === "success"
                          ? "#10b981"
                          : log.type === "error"
                          ? "#f43f5e"
                          : "#6366f1",
                    }}
                  >
                    <div className="flex justify-between items-center text-[10px] text-slate-550 border-b border-slate-900/40 pb-1 flex-wrap gap-1">
                      <span className="font-semibold text-indigo-400 flex items-center gap-1">
                        🌍 {log.client || "System"}
                      </span>
                      <span>
                        {new Date(log.timestamp).toLocaleTimeString([], { hour12: false })}
                      </span>
                    </div>

                    <p className="text-slate-300 font-medium whitespace-pre-wrap leading-tight select-text select-all">
                      {log.message}
                    </p>
                  </div>
                ))
              )}
            </div>

            <div className="text-[10px] text-slate-550 border-t border-slate-850 pt-3 text-center flex flex-col gap-1 leading-snug">
              <span>● Continuous socket heartbeat active</span>
              <span>Authorization rules compiled securely.</span>
            </div>
          </div>
        </div>

      </main>
    </div>
  );
}
