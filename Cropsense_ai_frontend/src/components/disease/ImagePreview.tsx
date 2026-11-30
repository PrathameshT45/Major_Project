import { X } from "lucide-react";
import { useLanguage } from "../../contexts/LanguageContext";

interface ImagePreviewProps {
  imageUrl: string;
  onClear: () => void;
}

export default function ImagePreview({ imageUrl, onClear }: ImagePreviewProps) {
  const { t } = useLanguage();
  return (
    <div className="relative overflow-hidden rounded-2xl border border-surface-200 bg-surface-50 dark:border-surface-700 dark:bg-surface-900">
      <img
        src={imageUrl}
        alt={t.uploadedCropImage}
        className="mx-auto max-h-80 w-full object-contain"
      />
      <button
        type="button"
        onClick={onClear}
        className="absolute right-3 top-3 flex h-11 w-11 items-center justify-center rounded-full bg-white/90 text-surface-600 shadow-sm backdrop-blur transition-colors hover:bg-white hover:text-surface-900 dark:bg-surface-800/90 dark:text-surface-300 dark:hover:bg-surface-700 dark:hover:text-white"
        aria-label={t.removeImage}
      >
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
