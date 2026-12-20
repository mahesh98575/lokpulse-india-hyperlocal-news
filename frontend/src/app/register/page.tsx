"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { useI18n } from "@/lib/i18n";

export default function RegisterPage() {
  const router = useRouter();
  const { register } = useAuth();
  const { brandName } = useI18n();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await register(email, fullName, password);
      router.push("/onboarding");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create account.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md px-4 py-14">
      <div className="rounded-xl border border-[#e5e2dc] bg-white p-8 shadow-sm">
        <p className="text-xs font-semibold uppercase tracking-widest text-[#b45309]">{brandName}</p>
        <h1 className="mt-2 editorial-headline text-3xl font-semibold text-[#111827]">Create your account</h1>
        <p className="mt-2 text-sm text-[#4b5563]">
          Next, explicitly choose your language, home state, district, and interests. We never guess your location from IP.
        </p>

        {error && (
          <div className="mt-4 rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label htmlFor="reg-name" className="block text-sm font-medium text-[#111827]">
              Full name
            </label>
            <input
              id="reg-name"
              type="text"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="e.g. Karthik Reddy"
              className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
            />
          </div>

          <div>
            <label htmlFor="reg-email" className="block text-sm font-medium text-[#111827]">
              Email address
            </label>
            <input
              id="reg-email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
            />
          </div>

          <div>
            <label htmlFor="reg-password" className="block text-sm font-medium text-[#111827]">
              Password
            </label>
            <input
              id="reg-password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="At least 8 characters"
              className="mt-1 w-full rounded-md border border-[#d6d2c9] bg-white px-3 py-2 text-sm focus:border-[#1e3a5f] focus:outline-none focus:ring-1 focus:ring-[#1e3a5f]"
            />
          </div>

          <button
            type="submit"
            id="reg-submit-btn"
            disabled={submitting}
            className="w-full rounded-md bg-[#1e3a5f] py-2.5 text-sm font-semibold text-white hover:bg-[#152b47] disabled:opacity-60 transition-colors"
          >
            {submitting ? "Creating account..." : "Continue to onboarding"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-[#4b5563]">
          Already have an account?{" "}
          <Link href="/login" className="font-semibold text-[#1e3a5f] hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
