import { useState, useRef, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { MailCheck, Mail, ArrowLeft } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";
import { authApi } from "./authApi";
import type { ForgotPasswordErrors, ApiError } from "./types";
import { validateForgotPassword, hasErrors } from "./validation";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { FormField } from "../../components/ui/FormField";
import { Alert } from "../../components/ui/Alert";

export default function ForgotPassword() {
  const { t } = useLanguage();
  const [email, setEmail] = useState("");
  const [errors, setErrors] = useState<ForgotPasswordErrors>({});
  const [submitting, setSubmitting] = useState(false);
  const [succeeded, setSucceeded] = useState(false);
  const [resetUrl, setResetUrl] = useState<string>();

  const emailRef = useRef<HTMLInputElement>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    const fieldErrors = validateForgotPassword(
      { email },
      t as Record<string, string>
    );

    if (hasErrors(fieldErrors)) {
      setErrors(fieldErrors);
      emailRef.current?.focus();
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      const result = await authApi.forgotPassword({ email: email.trim() });
      setResetUrl(result.resetUrl);
      setSucceeded(true);
    } catch (err) {
      const apiErr = err as ApiError;
      const msg =
        apiErr.code === "NETWORK_ERROR"
          ? t.authErrorNetwork
          : apiErr.code === "TIMEOUT"
          ? t.authErrorTimeout
          : t.authErrorGeneric;
      setErrors({ form: msg });
    } finally {
      setSubmitting(false);
    }
  }

  // ── Success state ──────────────────────────────────────────────────────────
  if (succeeded) {
    return (
      <div className="animate-fade-in-up text-center">
        <div className="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-100 dark:bg-primary-900/30">
          <MailCheck className="h-8 w-8 text-primary-600 dark:text-primary-400" />
        </div>
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50 mb-3">
          {t.forgotPasswordSuccessHeadline}
        </h2>
        <p className="text-sm text-surface-500 dark:text-surface-400 leading-relaxed mb-6">
          {t.forgotPasswordSuccessBody}
        </p>
        {resetUrl && (
          <a
            href={resetUrl}
            className="mb-6 inline-flex w-full items-center justify-center rounded-xl bg-primary-600 px-5 py-3 text-sm font-semibold text-white transition-colors hover:bg-primary-700"
          >
            {t.openResetLink}
          </a>
        )}
        <Link
          to="/sign-in"
          className="inline-flex items-center gap-2 text-sm font-medium text-primary-600 hover:underline dark:text-primary-400"
        >
          <ArrowLeft className="h-4 w-4" />
          {t.backToSignIn}
        </Link>
      </div>
    );
  }

  // ── Form state ─────────────────────────────────────────────────────────────
  return (
    <div className="animate-fade-in-up">
      <div className="mb-8">
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50">
          {t.forgotPasswordHeadline}
        </h2>
        <p className="mt-2 text-sm text-surface-500 dark:text-surface-400">
          {t.forgotPasswordSubtitle}
        </p>
      </div>

      {errors.form && (
        <Alert variant="danger" className="mb-6">
          {errors.form}
        </Alert>
      )}

      <form onSubmit={handleSubmit} noValidate className="space-y-5">
        <FormField
          label={t.emailLabel}
          htmlFor="forgot-email"
          error={errors.email}
          required
        >
          <Input
            id="forgot-email"
            ref={emailRef}
            type="email"
            autoComplete="email"
            placeholder={t.emailPlaceholder}
            leftAdornment={<Mail className="h-4 w-4" />}
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            hasError={!!errors.email}
            disabled={submitting}
          />
        </FormField>

        <Button
          type="submit"
          fullWidth
          loading={submitting}
          className="mt-2"
        >
          {submitting ? t.sendingResetLink : t.sendResetLink}
        </Button>
      </form>

      <p className="mt-6 text-center">
        <Link
          to="/sign-in"
          className="inline-flex items-center gap-2 text-sm font-medium text-primary-600 hover:underline dark:text-primary-400"
        >
          <ArrowLeft className="h-4 w-4" />
          {t.backToSignIn}
        </Link>
      </p>
    </div>
  );
}
