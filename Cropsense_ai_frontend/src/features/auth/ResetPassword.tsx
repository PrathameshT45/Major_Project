import { useState, useRef, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { CheckCircle2, AlertTriangle } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";
import { authApi } from "./authApi";
import type { ResetPasswordErrors, ApiError } from "./types";
import {
  validateResetPassword,
  hasErrors,
  getPasswordStrength,
  type PasswordStrength,
} from "./validation";
import { Button } from "../../components/ui/Button";
import { PasswordInput } from "../../components/ui/PasswordInput";
import { FormField } from "../../components/ui/FormField";
import { Alert } from "../../components/ui/Alert";
import { cn } from "../../lib/utils";
import { Check, X } from "lucide-react";

const STRENGTH_COLORS: Record<PasswordStrength["score"], string> = {
  0: "bg-surface-200 dark:bg-surface-700",
  1: "bg-danger-500",
  2: "bg-amber-500",
  3: "bg-primary-400",
  4: "bg-primary-600",
};

const STRENGTH_WIDTH: Record<PasswordStrength["score"], string> = {
  0: "w-0",
  1: "w-1/4",
  2: "w-2/4",
  3: "w-3/4",
  4: "w-full",
};

export default function ResetPassword() {
  const { t } = useLanguage();
  // Token comes from the URL path parameter handled by the router,
  // but we also support ?token= for email-link compatibility
  const [searchParams] = useSearchParams();
  const token = searchParams.get("token") ?? "";

  const [form, setForm] = useState({ password: "", confirmPassword: "" });
  const [errors, setErrors] = useState<ResetPasswordErrors>({});
  const [submitting, setSubmitting] = useState(false);
  const [succeeded, setSucceeded] = useState(false);
  const [invalidToken] = useState(!token); // token missing on mount = invalid link

  const passwordRef = useRef<HTMLInputElement>(null);
  const strength = getPasswordStrength(form.password);

  const strengthLabels: Record<PasswordStrength["score"], string> = {
    0: "",
    1: t.strengthWeak,
    2: t.strengthFair,
    3: t.strengthGood,
    4: t.strengthStrong,
  };

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    const fieldErrors = validateResetPassword(form, t as Record<string, string>);
    if (hasErrors(fieldErrors)) {
      setErrors(fieldErrors);
      if (fieldErrors.password) passwordRef.current?.focus();
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      await authApi.resetPassword({ token, password: form.password });
      setSucceeded(true);
    } catch (err) {
      const apiErr = err as ApiError;
      const msg =
        apiErr.code === "NETWORK_ERROR"
          ? t.authErrorNetwork
          : apiErr.code === "TIMEOUT"
          ? t.authErrorTimeout
          : apiErr.code === "RESET_TOKEN_INVALID"
          ? t.resetPasswordExpiredBody
          : apiErr.code === "PASSWORD_UNCHANGED"
          ? t.authErrorPasswordUnchanged
          : t.authErrorGeneric;
      setErrors({ ...apiErr.fieldErrors, form: msg });
    } finally {
      setSubmitting(false);
    }
  }

  // ── Invalid / expired link ─────────────────────────────────────────────────
  if (invalidToken) {
    return (
      <div className="animate-fade-in-up text-center">
        <div className="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-amber-50 dark:bg-amber-900/20">
          <AlertTriangle className="h-8 w-8 text-amber-600 dark:text-amber-400" />
        </div>
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50 mb-3">
          {t.resetPasswordExpiredHeadline}
        </h2>
        <p className="text-sm text-surface-500 dark:text-surface-400 leading-relaxed mb-8">
          {t.resetPasswordExpiredBody}
        </p>
        <div className="flex flex-col gap-3">
          <Link
            to="/forgot-password"
            className="inline-flex w-full items-center justify-center rounded-xl bg-primary-600 px-5 py-3 text-sm font-semibold text-white hover:bg-primary-700 transition-colors"
          >
            {t.requestNewLink}
          </Link>
          <Link
            to="/sign-in"
            className="text-sm font-medium text-primary-600 hover:underline dark:text-primary-400"
          >
            {t.goToSignIn}
          </Link>
        </div>
      </div>
    );
  }

  // ── Success state ──────────────────────────────────────────────────────────
  if (succeeded) {
    return (
      <div className="animate-fade-in-up text-center">
        <div className="mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-primary-100 dark:bg-primary-900/30">
          <CheckCircle2 className="h-8 w-8 text-primary-600 dark:text-primary-400" />
        </div>
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50 mb-3">
          {t.resetPasswordSuccessHeadline}
        </h2>
        <p className="text-sm text-surface-500 dark:text-surface-400 leading-relaxed mb-8">
          {t.resetPasswordSuccessBody}
        </p>
        <Link
          to="/sign-in"
          className="inline-flex w-full items-center justify-center rounded-xl bg-primary-600 px-5 py-3 text-sm font-semibold text-white hover:bg-primary-700 transition-colors"
        >
          {t.goToSignIn}
        </Link>
      </div>
    );
  }

  // ── Form ───────────────────────────────────────────────────────────────────
  return (
    <div className="animate-fade-in-up">
      <div className="mb-8">
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50">
          {t.resetPasswordHeadline}
        </h2>
        <p className="mt-2 text-sm text-surface-500 dark:text-surface-400">
          {t.resetPasswordSubtitle}
        </p>
      </div>

      {errors.form && (
        <Alert variant="danger" className="mb-6">
          {errors.form}
        </Alert>
      )}

      <form onSubmit={handleSubmit} noValidate className="space-y-5">
        <FormField
          label={t.newPasswordLabel}
          htmlFor="reset-password"
          error={errors.password}
          required
        >
          <PasswordInput
            id="reset-password"
            ref={passwordRef}
            autoComplete="new-password"
            placeholder={t.newPasswordPlaceholder}
            value={form.password}
            onChange={(e) =>
              setForm((f) => ({ ...f, password: e.target.value }))
            }
            hasError={!!errors.password}
            disabled={submitting}
          />

          {/* Strength meter */}
          {form.password.length > 0 && (
            <div className="mt-2 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-surface-400">{t.strengthLabel}</span>
                <span
                  className={cn(
                    "font-medium transition-colors duration-200",
                    strength.score <= 1
                      ? "text-danger-600"
                      : strength.score === 2
                      ? "text-amber-600"
                      : "text-primary-600"
                  )}
                >
                  {strengthLabels[strength.score]}
                </span>
              </div>
              <div className="h-1 w-full rounded-full bg-surface-200 dark:bg-surface-700">
                <div
                  className={cn(
                    "h-full rounded-full transition-all duration-300",
                    STRENGTH_COLORS[strength.score],
                    STRENGTH_WIDTH[strength.score]
                  )}
                />
              </div>
              <ul className="grid grid-cols-2 gap-x-4 gap-y-1">
                {(
                  [
                    ["length", t.passwordRuleLength],
                    ["uppercase", t.passwordRuleUppercase],
                    ["lowercase", t.passwordRuleLowercase],
                    ["number", t.passwordRuleNumber],
                    ["special", t.passwordRuleSpecial],
                  ] as [keyof typeof strength.rules, string][]
                ).map(([rule, label]) => (
                  <li
                    key={rule}
                    className={cn(
                      "flex items-center gap-1 text-xs transition-colors duration-150",
                      strength.rules[rule]
                        ? "text-primary-600 dark:text-primary-400"
                        : "text-surface-400"
                    )}
                  >
                    {strength.rules[rule] ? (
                      <Check className="h-3 w-3 shrink-0" />
                    ) : (
                      <X className="h-3 w-3 shrink-0" />
                    )}
                    {label}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </FormField>

        <FormField
          label={t.confirmPasswordLabel}
          htmlFor="reset-confirm"
          error={errors.confirmPassword}
          required
        >
          <PasswordInput
            id="reset-confirm"
            autoComplete="new-password"
            placeholder={t.confirmPasswordPlaceholder}
            value={form.confirmPassword}
            onChange={(e) =>
              setForm((f) => ({ ...f, confirmPassword: e.target.value }))
            }
            hasError={!!errors.confirmPassword}
            disabled={submitting}
          />
        </FormField>

        <Button
          type="submit"
          fullWidth
          loading={submitting}
          className="mt-2"
        >
          {submitting ? t.resettingPassword : t.resetPassword}
        </Button>
      </form>
    </div>
  );
}
