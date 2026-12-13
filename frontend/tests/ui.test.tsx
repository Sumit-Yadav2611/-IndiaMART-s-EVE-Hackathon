import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import LandingPage from "@/app/page";
import { LanguageProvider } from "@/lib/i18n";
import { ApprovalModal } from "@/components/ApprovalModal";
import { ConfidenceBadge } from "@/components/ConfidenceBadge";

describe("ExportSaathi AI Frontend Components", () => {
  it("renders landing page and toggles between English and Hindi", () => {
    render(
      <LanguageProvider>
        <LandingPage />
      </LanguageProvider>
    );
    expect(screen.getAllByText(/Your First Export\. Your Trusted AI Trade Partner\./i).length).toBeGreaterThan(0);

    const hiBtn = screen.getByRole("button", { name: "हिंदी" });
    fireEvent.click(hiBtn);
    expect(screen.getAllByText(/आपका पहला निर्यात। आपका विश्वसनीय AI व्यापार साथी।/).length).toBeGreaterThan(0);
  });

  it("renders confidence labels distinctly", () => {
    render(<ConfidenceBadge label="Missing Information" />);
    expect(screen.getByText("Missing Information")).toBeInTheDocument();
  });

  it("requires explicit human decision in ApprovalModal", async () => {
    const onDecide = vi.fn().mockResolvedValue(undefined);
    const onClose = vi.fn();
    render(
      <ApprovalModal
        approval={{
          id: 42,
          title: "Approve Email to Oakhaven",
          action_description: "Confirm draft before sending.",
          risks: ["Verify buyer phone number first"],
          expected_consequences: "Marks draft approved.",
          draft_content: "Subject: Re: Export Enquiry",
          draft_content_hi: "यह ईमेल ड्राफ्ट अनुमोदन के लिए है।",
        }}
        onClose={onClose}
        onDecide={onDecide}
      />
    );
    expect(screen.getByText(/Human-in-the-Loop Approval Required/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Explicitly Approve/i }));
    await waitFor(() => {
      expect(onDecide).toHaveBeenCalledWith(42, "APPROVED", "");
    });
  });
});
