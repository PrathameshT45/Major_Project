import type {
  SignInErrors,
  SignInPayload,
  SignUpErrors,
  SignUpPayload,
  ForgotPasswordErrors,
  ForgotPasswordPayload,
  ResetPasswordErrors,
} from "./types";

// ─── Helpers ─────────────────────────────────────────────────────────────────

function isEmail(value: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value.trim());
}

const PASSWORD_MIN = 8;

export interface PasswordStrength {
  score: 0 | 1 | 2 | 3 | 4; // 0 = none, 4 = strong
  rules: {
    length: boolean;
    uppercase: boolean;
    lowercase: boolean;
    number: boolean;
    special: boolean;
  };
}

export function getPasswordStrength(password: string): PasswordStrength {
  const rules = {
    length: password.length >= PASSWORD_MIN,
    uppercase: /[A-Z]/.test(password),
    lowercase: /[a-z]/.test(password),
    number: /\d/.test(password),
    special: /[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?`~]/.test(password),
  };

  const passed = Object.values(rules).filter(Boolean).length as 0 | 1 | 2 | 3 | 4 | 5;
  // Map 5 rules → score 0-4
  const score = passed === 0 ? 0 : passed <= 2 ? 1 : passed === 3 ? 2 : passed === 4 ? 3 : 4;

  return { score: score as 0 | 1 | 2 | 3 | 4, rules };
}

// ─── Sign In ─────────────────────────────────────────────────────────────────

export function validateSignIn(
  data: SignInPayload,
  t: Record<string, string>
): SignInErrors {
  const errors: SignInErrors = {};

  if (!data.email.trim()) {
    errors.email = t.fieldRequired;
  } else if (!isEmail(data.email)) {
    errors.email = t.fieldEmailInvalid;
  }

  if (!data.password) {
    errors.password = t.fieldRequired;
  } else if (data.password.length < PASSWORD_MIN) {
    errors.password = t.fieldPasswordTooShort;
  }

  return errors;
}

// ─── Sign Up ─────────────────────────────────────────────────────────────────

export function validateSignUp(
  data: SignUpPayload & { confirmPassword: string },
  t: Record<string, string>
): SignUpErrors {
  const errors: SignUpErrors = {};

  if (!data.name.trim()) {
    errors.name = t.fieldRequired;
  } else if (data.name.trim().length < 2) {
    errors.name = t.fieldNameTooShort;
  } else if (data.name.trim().length > 80) {
    errors.name = t.fieldNameTooLong;
  }

  if (!data.email.trim()) {
    errors.email = t.fieldRequired;
  } else if (!isEmail(data.email)) {
    errors.email = t.fieldEmailInvalid;
  } else if (data.email.trim().length > 254) {
    errors.email = t.fieldEmailInvalid;
  }

  if (!data.password) {
    errors.password = t.fieldRequired;
  } else if (data.password.length < PASSWORD_MIN || data.password.length > 128) {
    errors.password = t.fieldPasswordTooShort;
  } else if (getPasswordStrength(data.password).score < 4) {
    errors.password = t.fieldPasswordWeak;
  }

  if (!data.confirmPassword) {
    errors.confirmPassword = t.fieldRequired;
  } else if (data.password !== data.confirmPassword) {
    errors.confirmPassword = t.fieldPasswordMismatch;
  }

  if (!data.agreedToTerms) {
    errors.agreedToTerms = t.fieldTermsRequired;
  }

  return errors;
}

// ─── Forgot Password ──────────────────────────────────────────────────────────

export function validateForgotPassword(
  data: ForgotPasswordPayload,
  t: Record<string, string>
): ForgotPasswordErrors {
  const errors: ForgotPasswordErrors = {};

  if (!data.email.trim()) {
    errors.email = t.fieldRequired;
  } else if (!isEmail(data.email)) {
    errors.email = t.fieldEmailInvalid;
  }

  return errors;
}

// ─── Reset Password ───────────────────────────────────────────────────────────

export function validateResetPassword(
  data: { password: string; confirmPassword: string },
  t: Record<string, string>
): ResetPasswordErrors {
  const errors: ResetPasswordErrors = {};

  if (!data.password) {
    errors.password = t.fieldRequired;
  } else if (data.password.length < PASSWORD_MIN || data.password.length > 128) {
    errors.password = t.fieldPasswordTooShort;
  } else if (getPasswordStrength(data.password).score < 4) {
    errors.password = t.fieldPasswordWeak;
  }

  if (!data.confirmPassword) {
    errors.confirmPassword = t.fieldRequired;
  } else if (data.password !== data.confirmPassword) {
    errors.confirmPassword = t.fieldPasswordMismatch;
  }

  return errors;
}

export function hasErrors(errors: Record<string, unknown>): boolean {
  return Object.keys(errors).length > 0;
}
