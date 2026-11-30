import { useState, useRef, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Check, Mail, User, X } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";
import { useAuth } from "../../contexts/AuthContext";
import { authApi } from "./authApi";
import type { SignUpPayload, SignUpErrors, ApiError } from "./types";
import {
  validateSignUp,
  hasErrors,
  getPasswordStrength,
  type PasswordStrength,
} from "./validation";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { PasswordInput } from "../../components/ui/PasswordInput";
import { FormField } from "../../components/ui/FormField";
import { Checkbox } from "../../components/ui/Checkbox";
import { Alert } from "../../components/ui/Alert";
import { cn } from "../../lib/utils";

function mapApiError(err: ApiError, t: Record<string, string>): string {
  switch (err.code) {
    case "EMAIL_TAKEN":
      return t.authErrorEmailTaken;
    case "NETWORK_ERROR":
      return t.authErrorNetwork;
    case "TIMEOUT":
      return t.authErrorTimeout;
    default:
      return t.authErrorGeneric;
  }
}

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

export default function SignUp() {
  const { t } = useLanguage();
  const { setUser } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: "",
    agreedToTerms: false,
  });
  const [errors, setErrors] = useState<SignUpErrors>({});
  const [submitting, setSubmitting] = useState(false);
  const [legalDocument, setLegalDocument] = useState<"terms" | "privacy" | null>(null);
  const legalDialogRef = useRef<HTMLDialogElement>(null);
  const strength = getPasswordStrength(form.password);

  const nameRef = useRef<HTMLInputElement>(null);
  const emailRef = useRef<HTMLInputElement>(null);
  const passwordRef = useRef<HTMLInputElement>(null);
  const confirmPasswordRef = useRef<HTMLInputElement>(null);

  const strengthLabels: Record<PasswordStrength["score"], string> = {
    0: "",
    1: t.strengthWeak,
    2: t.strengthFair,
    3: t.strengthGood,
    4: t.strengthStrong,
  };

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    const fieldErrors = validateSignUp(
      { ...form, agreedToTerms: form.agreedToTerms },
      t as Record<string, string>
    );

    if (hasErrors(fieldErrors)) {
      setErrors(fieldErrors);
      if (fieldErrors.name) nameRef.current?.focus();
      else if (fieldErrors.email) emailRef.current?.focus();
      else if (fieldErrors.password) passwordRef.current?.focus();
      else if (fieldErrors.confirmPassword) confirmPasswordRef.current?.focus();
      return;
    }

    setErrors({});
    setSubmitting(true);

    const payload: SignUpPayload = {
      name: form.name.trim(),
      email: form.email.trim(),
      password: form.password,
      agreedToTerms: form.agreedToTerms,
    };

    try {
      const user = await authApi.signUp(payload);
      setUser(user);
      navigate("/dashboard", { replace: true });
    } catch (err) {
      const apiErr = err as ApiError;
      if (apiErr.fieldErrors) {
        setErrors({
          ...apiErr.fieldErrors,
          ...(apiErr.code === "EMAIL_TAKEN" ? { email: t.authErrorEmailTaken } : {}),
          form: mapApiError(apiErr, t as Record<string, string>),
        } as SignUpErrors);
      } else {
        setErrors({ form: mapApiError(apiErr, t as Record<string, string>) } as SignUpErrors);
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="animate-fade-in-up">
      <div className="mb-8">
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50">
          {t.signUpHeadline}
        </h2>
        <p className="mt-2 text-sm text-surface-500 dark:text-surface-400">
          {t.signUpSubtitle}
        </p>
      </div>

      {(errors as { form?: string }).form && (
        <Alert variant="danger" className="mb-6">
          {errors.form}
        </Alert>
      )}

      <form onSubmit={handleSubmit} noValidate className="space-y-5">
        <FormField label={t.fullNameLabel} htmlFor="signup-name" error={errors.name} required>
          <Input
            id="signup-name"
            ref={nameRef}
            type="text"
            autoComplete="name"
            placeholder={t.fullNamePlaceholder}
            leftAdornment={<User className="h-4 w-4" />}
            value={form.name}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            hasError={!!errors.name}
            disabled={submitting}
          />
        </FormField>

        <FormField label={t.emailLabel} htmlFor="signup-email" error={errors.email} required>
          <Input
            id="signup-email"
            ref={emailRef}
            type="email"
            autoComplete="email"
            placeholder={t.emailPlaceholder}
            leftAdornment={<Mail className="h-4 w-4" />}
            value={form.email}
            onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
            hasError={!!errors.email}
            disabled={submitting}
          />
        </FormField>

        <FormField label={t.newPasswordLabel} htmlFor="signup-password" error={errors.password} required>
          <PasswordInput
            id="signup-password"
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
              {/* Bar track */}
              <div className="h-1 w-full rounded-full bg-surface-200 dark:bg-surface-700">
                <div
                  className={cn(
                    "h-full rounded-full transition-all duration-300",
                    STRENGTH_COLORS[strength.score],
                    STRENGTH_WIDTH[strength.score]
                  )}
                />
              </div>
              {/* Rules checklist */}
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
          htmlFor="signup-confirm"
          error={errors.confirmPassword}
          required
        >
          <PasswordInput
            id="signup-confirm"
            ref={confirmPasswordRef}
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

        <FormField
          label=""
          htmlFor="signup-terms"
          error={errors.agreedToTerms}
        >
          <Checkbox
            id="signup-terms"
            hasError={!!errors.agreedToTerms}
            checked={form.agreedToTerms}
            onChange={(e) =>
              setForm((f) => ({ ...f, agreedToTerms: e.target.checked }))
            }
            label={
              <span>
                {t.agreeToTerms}{" "}
                <button
                  type="button"
                  onClick={(event) => {
                    event.preventDefault();
                    setLegalDocument("terms");
                    legalDialogRef.current?.showModal();
                  }}
                  className="font-medium text-primary-600 hover:underline dark:text-primary-400"
                >
                  {t.termsLink}
                </button>{" "}
                {t.andText}{" "}
                <button
                  type="button"
                  onClick={(event) => {
                    event.preventDefault();
                    setLegalDocument("privacy");
                    legalDialogRef.current?.showModal();
                  }}
                  className="font-medium text-primary-600 hover:underline dark:text-primary-400"
                >
                  {t.privacyLink}
                </button>
              </span>
            }
          />
        </FormField>

        <Button
          type="submit"
          fullWidth
          loading={submitting}
          className="mt-2"
        >
          {submitting ? t.creatingAccount : t.signUp}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-surface-500 dark:text-surface-400">
        {t.alreadyHaveAccount}{" "}
        <Link
          to="/sign-in"
          className="font-medium text-primary-600 hover:underline dark:text-primary-400"
        >
          {t.signInLink}
        </Link>
      </p>

      <dialog
        ref={legalDialogRef}
        aria-labelledby="legal-dialog-title"
        onClose={() => setLegalDocument(null)}
        onClick={(event) => {
          if (event.target === event.currentTarget) legalDialogRef.current?.close();
        }}
        className="m-auto w-[calc(100%_-_2rem)] max-w-lg rounded-2xl border border-surface-200 bg-white p-0 text-surface-900 shadow-2xl backdrop:bg-black/50 dark:border-surface-700 dark:bg-surface-800 dark:text-white"
      >
        <div className="flex items-center justify-between border-b border-surface-100 px-6 py-5 dark:border-surface-700">
          <h2 id="legal-dialog-title" className="text-lg font-bold">
            {legalDocument === "terms" ? t.termsTitle : t.privacyTitle}
          </h2>
          <button
            type="button"
            onClick={() => legalDialogRef.current?.close()}
            className="flex h-10 w-10 items-center justify-center rounded-xl text-surface-500 hover:bg-surface-100 dark:hover:bg-surface-700"
            aria-label={t.closeDialog}
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="px-6 py-6">
          <p className="text-sm leading-7 text-surface-600 dark:text-surface-300">
            {legalDocument === "terms" ? t.termsBody : t.privacyBody}
          </p>
          <button
            type="button"
            onClick={() => legalDialogRef.current?.close()}
            className="mt-6 min-h-11 w-full rounded-xl bg-primary-600 px-5 text-sm font-semibold text-white hover:bg-primary-700"
          >
            {t.cancel}
          </button>
        </div>
      </dialog>
    </div>
  );
}
