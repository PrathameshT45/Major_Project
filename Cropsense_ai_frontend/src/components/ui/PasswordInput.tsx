import { forwardRef, useState, type InputHTMLAttributes } from "react";
import { Eye, EyeOff } from "lucide-react";
import { cn } from "../../lib/utils";
import { Input } from "./Input";
import { useLanguage } from "../../contexts/LanguageContext";

export interface PasswordInputProps
  extends Omit<InputHTMLAttributes<HTMLInputElement>, "type"> {
  hasError?: boolean;
}

const PasswordInput = forwardRef<HTMLInputElement, PasswordInputProps>(
  ({ className, hasError, ...props }, ref) => {
    const [visible, setVisible] = useState(false);
    const { t } = useLanguage();

    return (
      <Input
        ref={ref}
        type={visible ? "text" : "password"}
        hasError={hasError}
        className={className}
        rightAdornment={
          <button
            type="button"
            onClick={() => setVisible((v) => !v)}
            aria-label={visible ? t.hidePassword : t.showPassword}
            className={cn(
              "flex h-[44px] w-[44px] items-center justify-center rounded-r-xl",
              "text-surface-400 hover:text-surface-600",
              "dark:text-surface-500 dark:hover:text-surface-300",
              "transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500/40"
            )}
          >
            {visible ? (
              <EyeOff className="h-4 w-4" />
            ) : (
              <Eye className="h-4 w-4" />
            )}
          </button>
        }
        {...props}
      />
    );
  }
);

PasswordInput.displayName = "PasswordInput";
export { PasswordInput };
