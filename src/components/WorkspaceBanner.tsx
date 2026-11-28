import { ArrowUpRight, MessageCircle, X } from 'lucide-react';
import { useState } from 'react';
import { LINKS_SOCIAIS } from '../data/posts';

const DISMISS_STORAGE_KEY = 'laisraniele_workspace_bar_closed';

export function WorkspaceTopBar() {
  const [dismissed, setDismissed] = useState<boolean>(() => {
    if (typeof window === 'undefined') return false;
    try {
      return window.sessionStorage.getItem(DISMISS_STORAGE_KEY) === '1';
    } catch {
      return false;
    }
  });

  if (dismissed) {
    return null;
  }

  const handleDismiss = () => {
    setDismissed(true);
    try {
      window.sessionStorage.setItem(DISMISS_STORAGE_KEY, '1');
    } catch {
      // Ignore storage errors
    }
  };

  return (
    <div className="border-b border-[#E4E4E7] bg-[#EDE9FE]/65 dark:border-[#2A243D] dark:bg-[#161321]">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-2 px-3 py-1.5 text-[11px] sm:gap-4 sm:px-6 sm:py-2 sm:text-[13px]">
        <div className="flex min-w-0 flex-1 flex-wrap items-center gap-x-2.5 gap-y-0.5 sm:gap-x-4">
          <p className="min-w-0 leading-snug text-[#18181B] dark:text-[#F3F4F6]">
            <span className="font-semibold text-[#6D28D9] dark:text-[#C4B5FD]">
              Google Workspace + Gemini:
            </span>{' '}
            <span className="hidden text-[#52525B] sm:inline dark:text-[#9CA3AF]">
              conheça os planos e peça um código promocional comigo.
            </span>
          </p>

          <div className="flex min-w-0 items-center gap-x-2.5 sm:gap-x-3.5">
            <a
              href={LINKS_SOCIAIS.workspaceAfiliado}
              target="_blank"
              rel="noopener noreferrer sponsored"
              className="inline-flex items-center gap-0.5 font-semibold text-[#7C3AED] transition-colors hover:text-[#6D28D9] dark:text-[#C4B5FD] dark:hover:text-[#F3F4F6] whitespace-nowrap"
            >
              <span>Ver planos</span>
              <ArrowUpRight className="h-3 w-3 shrink-0 sm:h-3.5 sm:w-3.5" aria-hidden="true" />
            </a>

            <span
              aria-hidden="true"
              className="text-[#D4D4D8] dark:text-[#2A243D]"
            >
              ·
            </span>

            <a
              href={LINKS_SOCIAIS.whatsappCupom}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 font-medium text-[#52525B] transition-colors hover:text-[#18181B] dark:text-[#9CA3AF] dark:hover:text-[#F3F4F6] whitespace-nowrap"
            >
              <MessageCircle className="h-3 w-3 shrink-0 sm:h-3.5 sm:w-3.5" aria-hidden="true" />
              <span className="sm:hidden">Cupom</span>
              <span className="hidden sm:inline">Pedir cupom no WhatsApp</span>
            </a>
          </div>
        </div>

        <button
          type="button"
          onClick={handleDismiss}
          aria-label="Fechar aviso do Google Workspace"
          title="Fechar aviso"
          className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md text-[#52525B] transition-colors hover:bg-[#7C3AED]/10 hover:text-[#18181B] focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#7C3AED] dark:text-[#9CA3AF] dark:hover:bg-[#8B5CF6]/15 dark:hover:text-[#F3F4F6] cursor-pointer"
        >
          <X className="h-3.5 w-3.5" aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}
