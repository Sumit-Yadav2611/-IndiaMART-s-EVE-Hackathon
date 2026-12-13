export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...(options?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(options?.headers || {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch {
      // ignore json error
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getHealth: () => request<any>("/api/health"),
  getDashboard: () => request<any>("/api/dashboard"),
  getEnquiries: () => request<any[]>("/api/enquiries"),
  getEnquiry: (id: number) => request<any>(`/api/enquiries/${id}`),
  createEnquiry: (payload: any) =>
    request<any>("/api/enquiries", { method: "POST", body: JSON.stringify(payload) }),
  analyzeEnquiry: (id: number) =>
    request<any>(`/api/enquiries/${id}/analyze`, { method: "POST" }),
  resetDemo: () => request<any>("/api/demo/reset", { method: "POST" }),

  calculateCosting: (payload: any) =>
    request<any>("/api/costing/calculate", { method: "POST", body: JSON.stringify(payload) }),
  getExchangeRate: () => request<any>("/api/costing/exchange-rate"),
  getTradeTerms: (term?: string) =>
    request<any>(`/api/trade-terms${term ? `?term=${encodeURIComponent(term)}` : ""}`),
  downloadCostingPdf: async (payload: any, proforma = false) => {
    const res = await fetch(`${API_BASE}/api/costing/pdf?proforma=${proforma}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Failed to generate PDF");
    return res.blob();
  },

  checkBuyerRisk: (payload: any) =>
    request<any>("/api/risk/check", { method: "POST", body: JSON.stringify(payload) }),

  getDocuments: (enquiryId: number, destinationCountry?: string) =>
    request<any>(
      `/api/documents/${enquiryId}${destinationCountry ? `?destination_country=${encodeURIComponent(destinationCountry)}` : ""}`
    ),
  updateDocument: (docId: number, payload: any) =>
    request<any>(`/api/documents/item/${docId}`, { method: "PATCH", body: JSON.stringify(payload) }),
  getReadiness: (enquiryId: number) => request<any>(`/api/readiness/${enquiryId}`),
  updateReadinessStage: (stageId: number, payload: any) =>
    request<any>(`/api/readiness/stage/${stageId}`, { method: "PATCH", body: JSON.stringify(payload) }),

  checkProduction: (payload: any) =>
    request<any>("/api/production/check", { method: "POST", body: JSON.stringify(payload) }),

  assessPackaging: (payload: any) =>
    request<any>("/api/packaging/assess", { method: "POST", body: JSON.stringify(payload) }),

  getConversations: () => request<any[]>("/api/assistant/conversations"),
  sendChat: (payload: any) =>
    request<any>("/api/assistant/chat", { method: "POST", body: JSON.stringify(payload) }),

  getApprovals: () => request<any[]>("/api/approvals"),
  draftEmail: (payload: any) =>
    request<any>("/api/approvals/draft-email", { method: "POST", body: JSON.stringify(payload) }),
  decideApproval: (id: number, decision: "APPROVED" | "REJECTED", reviewerNote = "") =>
    request<any>(`/api/approvals/${id}/decide`, {
      method: "POST",
      body: JSON.stringify({ decision, reviewer_note: reviewerNote }),
    }),
  getAgentExecutions: () => request<any[]>("/api/agent-executions"),

  getUploads: () => request<any[]>("/api/uploads"),
  uploadFile: (formData: FormData) =>
    request<any>("/api/uploads", { method: "POST", body: formData }),
};
