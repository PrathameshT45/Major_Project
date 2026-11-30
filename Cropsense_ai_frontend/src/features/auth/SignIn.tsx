import { useState, useRef, type FormEvent } from "react";
import { Mail } from "lucide-react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { useLanguage } from "../../contexts/LanguageContext";
import { useAuth } from "../../contexts/AuthContext";
import { authApi } from "./authApi";
import type { SignInPayload, SignInErrors, ApiError } from "./types";
import { validateSignIn, hasErrors } from "./validation";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { PasswordInput } from "../../components/ui/PasswordInput";
import { FormField } from "../../components/ui/FormField";
import { Checkbox } from "../../components/ui/Checkbox";
import { Alert } from "../../components/ui/Alert";

function mapApiError(err: ApiError, t: Record<string, string>): string {
  switch (err.code) {
    case "INVALID_CREDENTIALS":
      return t.authErrorInvalidCredentials;
    case "NETWORK_ERROR":
      return t.authErrorNetwork;
    case "TIMEOUT":
      return t.authErrorTimeout;
    default:
      return t.authErrorGeneric;
  }
}

export default function SignIn() {
  const { t } = useLanguage();
  const { setUser } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname ?? "/dashboard";

  const [form, setForm] = useState<SignInPayload>({
    email: "",
    password: "",
    remember: false,
  });
  const [errors, setErrors] = useState<SignInErrors>({});
  const [submitting, setSubmitting] = useState(false);

  const emailRef = useRef<HTMLInputElement>(null);
  const passwordRef = useRef<HTMLInputElement>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    const fieldErrors = validateSignIn(form, t as Record<string, string>);

    if (hasErrors(fieldErrors)) {
      setErrors(fieldErrors);
      // Focus first invalid field
      if (fieldErrors.email) emailRef.current?.focus();
      else if (fieldErrors.password) passwordRef.current?.focus();
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      const user = await authApi.signIn(form);
      setUser(user);
      navigate(from, { replace: true });
    } catch (err) {
      const apiErr = err as ApiError;
      if (apiErr.fieldErrors) {
        setErrors({
          ...apiErr.fieldErrors,
          form: mapApiError(apiErr, t as Record<string, string>),
        });
      } else {
        setErrors({ form: mapApiError(apiErr, t as Record<string, string>) });
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="animate-fade-in-up">
      <div className="mb-8">
        <h2 className="font-display text-3xl text-surface-900 dark:text-surface-50">
          {t.signInHeadline}
        </h2>
        <p className="mt-2 text-sm text-surface-500 dark:text-surface-400">
          {t.signInSubtitle}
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
          htmlFor="signin-email"
          error={errors.email}
          required
        >
          <Input
            id="signin-email"
            ref={emailRef}
            type="email"
            autoComplete="email"
            placeholder={t.emailPlaceholder}
            leftAdornment={<Mail className="h-4 w-4" />}
            value={form.email}
            onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
            hasError={!!errors.email}
            disabled={submitting}
            aria-describedby={errors.email ? "signin-email-error" : undefined}
          />
        </FormField>

        <FormField
          label={t.passwordLabel}
          htmlFor="signin-password"
          error={errors.password}
          required
        >
          <PasswordInput
            id="signin-password"
            ref={passwordRef}
            autoComplete="current-password"
            placeholder={t.passwordPlaceholder}
            value={form.password}
            onChange={(e) =>
              setForm((f) => ({ ...f, password: e.target.value }))
            }
            hasError={!!errors.password}
            disabled={submitting}
          />
        </FormField>

        <div className="flex items-center justify-between">
          <Checkbox
            id="signin-remember"
            label={t.keepSignedIn}
            checked={form.remember}
            onChange={(e) =>
              setForm((f) => ({ ...f, remember: e.target.checked }))
            }
          />
          <Link
            to="/forgot-password"
            className="text-sm font-medium text-primary-600 hover:underline dark:text-primary-400"
          >
            {t.forgotPassword}
          </Link>
        </div>

        <Button
          type="submit"
          fullWidth
          loading={submitting}
          className="mt-2"
          aria-label={submitting ? t.signingIn : t.signIn}
        >
          {submitting ? t.signingIn : t.signIn}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-surface-500 dark:text-surface-400">
        {t.noAccount}{" "}
        <Link
          to="/sign-up"
          className="font-medium text-primary-600 hover:underline dark:text-primary-400"
        >
          {t.signUpLink}
        </Link>
      </p>
    </div>
  );
}
