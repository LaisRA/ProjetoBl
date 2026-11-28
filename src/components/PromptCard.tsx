import {
  Check,
  Copy,
  ExternalLink,
  Share2,
  SlidersHorizontal,
  Sparkles,
  Star,
} from 'lucide-react';
import { Fragment, useState, type CSSProperties } from 'react';
import type { GoogleAccent, PromptItem } from '../data/prompts';

function getGoogleAccentTextClass(accent: GoogleAccent): string {
  switch (accent) {
    case 'green':
      return 'text-[#15803D] dark:text-[#86EFAC]';
    case 'blue':
      return 'text-[#1D4ED8] dark:text-[#93C5FD]';
    case 'red':
      return 'text-[#B91C1C] dark:text-[#FCA5A5]';
    case 'yellow':
      return 'text-[#A16207] dark:text-[#FDE047]';
  }
}

export function HighlightedPromptText({
  text,
  allowedVariables,
  customValues,
}: {
  text: string;
  allowedVariables?: string[];
  customValues?: Record<string, string>;
}) {
  const parts = text.split(/(\[[^\]]+\])/g);
  const allowedSet = allowedVariables ? new Set(allowedVariables) : null;

  return (
    <>
      {parts.map((part, idx) => {
        if (part.startsWith('[') && part.endsWith(']')) {
          const key = part.slice(1, -1);
          if (allowedSet && !allowedSet.has(key)) {
            return <Fragment key={idx}>{part}</Fragment>;
          }
          const customValue = customValues?.[key]?.trim();

          if (customValue) {
            return (
              <mark
                key={idx}
                className="rounded bg-[#10B981]/15 px-1 py-0.5 font-medium text-[#047857] dark:bg-[#10B981]/20 dark:text-[#6EE7B7]"
              >
                {customValue}
              </mark>
            );
          }

          return (
            <span
              key={idx}
              className="rounded bg-[#EDE9FE] px-1 py-0.5 font-medium text-[#6D28D9] dark:bg-[#8B5CF6]/20 dark:text-[#C4B5FD]"
            >
              {part}
            </span>
          );
        }

        return <Fragment key={idx}>{part}</Fragment>;
      })}
    </>
  );
}

interface PromptCardProps {
  item: PromptItem;
  isFavorited: boolean;
  isCopied: boolean;
  isShared: boolean;
  selectedTag: string | null;
  variableCount: number;
  geminiUrl: string;
  revealDelay?: string;
  onToggleFavorite: (id: string) => void;
  onShare: (item: PromptItem) => void;
  onCopy: (item: PromptItem) => void;
  onCustomize: (item: PromptItem) => void;
  onSelectTag: (tag: string) => void;
}

export function PromptCard({
  item,
  isFavorited,
  isCopied,
  isShared,
  selectedTag,
  variableCount,
  geminiUrl,
  revealDelay,
  onToggleFavorite,
  onShare,
  onCopy,
  onCustomize,
  onSelectTag,
}: PromptCardProps) {
  const [tagsExpanded, setTagsExpanded] = useState(false);

  const revealStyle = revealDelay
    ? ({ '--reveal-delay': revealDelay } as CSSProperties)
    : undefined;

  const totalLines = item.prompt.split('\n').length;
  const hiddenLinesDesktop = totalLines > 7 ? totalLines - 6 : 0;

  const visibleTags = tagsExpanded ? item.tags : item.tags.slice(0, 3);
  const remainingTagsCount = Math.max(0, item.tags.length - 3);

  return (
    <article
      data-reveal=""
      style={revealStyle}
      className="card-interactive flex flex-col justify-between rounded-xl border border-[#E4E4E7] bg-[#FFFFFF] p-4 dark:border-[#2A243D] dark:bg-[#161321]"
    >
      <div className="flex flex-1 flex-col">
        {/* Card Header: Title + Framed Tool Label */}
        <div className="flex items-start justify-between gap-2.5">
          <h3
            title={item.titulo}
            className="font-display text-[14.5px] font-bold leading-[1.32] text-[#18181B] line-clamp-2 lg:line-clamp-1 dark:text-[#F3F4F6]"
          >
            {item.titulo}
          </h3>

          <span
            className={`inline-flex shrink-0 items-center rounded-md border border-[#E4E4E7] bg-[#FAFAFC] px-2 py-0.5 text-[11px] font-medium leading-tight whitespace-nowrap dark:border-[#2A243D] dark:bg-[#0D0B14] ${getGoogleAccentTextClass(
              item.corGoogle
            )}`}
          >
            {item.ferramenta}
          </span>
        </div>

        {/* 2-Line Description */}
        <p className="mt-1.5 text-xs leading-[1.45] text-[#52525B] line-clamp-2 dark:text-[#A1A1AA]">
          {item.descricao}
        </p>

        {/* Non-scrolling Prompt Preview Box with Soft Bottom Fade */}
        <div
          role="button"
          tabIndex={0}
          onClick={() => onCustomize(item)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              onCustomize(item);
            }
          }}
          title="Clique para visualizar ou personalizar o prompt completo"
          className="group relative mt-3 flex-1 overflow-hidden rounded-lg border border-[#E4E4E7]/90 bg-[#FAFAFC] px-3 py-2.5 font-sans text-[11.5px] leading-[1.5] text-[#3F3F46] transition-colors hover:border-[#7C3AED]/45 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#7C3AED] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#D4D4D8] dark:hover:border-[#8B5CF6]/55 cursor-pointer"
        >
          <p className="line-clamp-4 lg:line-clamp-6 whitespace-pre-line font-sans font-normal">
            <HighlightedPromptText
              text={item.prompt}
              allowedVariables={item.variaveis}
            />
          </p>

          {hiddenLinesDesktop > 0 && (
            <p className="mt-1.5 hidden text-[11px] font-medium text-[#71717A] lg:block dark:text-[#9CA3AF]">
              ... +{hiddenLinesDesktop} linhas
            </p>
          )}

          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-x-0 bottom-0 h-5 bg-gradient-to-t from-[#FAFAFC] via-[#FAFAFC]/70 to-transparent dark:from-[#0D0B14] dark:via-[#0D0B14]/70"
          />
        </div>

        {/* Keyword Tags at the Base of the Card */}
        {item.tags.length > 0 && (
          <div
            aria-label="Palavras-chave do prompt"
            className="mt-3 flex flex-wrap items-center gap-1.5"
          >
            {visibleTags.map((tag) => {
              const isSelected = selectedTag === tag;
              return (
                <button
                  key={tag}
                  type="button"
                  onClick={() => onSelectTag(tag)}
                  aria-pressed={isSelected}
                  className={`inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-medium leading-tight transition-colors duration-150 whitespace-nowrap cursor-pointer ${
                    isSelected
                      ? 'bg-[#7C3AED] text-white dark:bg-[#8B5CF6]'
                      : 'bg-[#EDE9FE]/85 text-[#6D28D9] hover:bg-[#DDD6FE] dark:bg-[#8B5CF6]/18 dark:text-[#C4B5FD] dark:hover:bg-[#8B5CF6]/30'
                  }`}
                >
                  {tag}
                </button>
              );
            })}

            {!tagsExpanded && remainingTagsCount > 0 && (
              <button
                type="button"
                onClick={() => setTagsExpanded(true)}
                aria-label={`Mostrar mais ${remainingTagsCount} tags`}
                className="inline-flex items-center rounded-md px-1.5 py-0.5 text-[11px] font-medium text-[#71717A] transition-colors hover:bg-[#F4F4F5] hover:text-[#18181B] dark:text-[#9CA3AF] dark:hover:bg-[#231E34] dark:hover:text-[#F3F4F6] cursor-pointer"
              >
                +{remainingTagsCount}
              </button>
            )}
          </div>
        )}
      </div>

      {/* Card Footer Bar: Actions Left + Share/Favorite/Gemini Right */}
      <div className="mt-3 flex items-center justify-between gap-2 border-t border-[#E4E4E7]/80 pt-2.5 dark:border-[#2A243D]/80">
        <div className="flex min-w-0 items-center gap-1.5">
          <button
            type="button"
            onClick={() => onCopy(item)}
            className={`inline-flex h-7 items-center gap-1 rounded-md px-2.5 text-[11.5px] font-semibold text-white transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#7C3AED] whitespace-nowrap shrink-0 cursor-pointer ${
              isCopied
                ? 'bg-[#10B981]'
                : 'bg-[#7C3AED] hover:bg-[#6D28D9] dark:bg-[#8B5CF6] dark:hover:bg-[#7C3AED]'
            }`}
          >
            {isCopied ? (
              <>
                <Check className="h-3 w-3" aria-hidden="true" />
                <span>Copiado!</span>
              </>
            ) : (
              <>
                <Copy className="h-3 w-3" aria-hidden="true" />
                <span>Copiar</span>
              </>
            )}
          </button>

          <button
            type="button"
            onClick={() => onCustomize(item)}
            className="inline-flex h-7 items-center gap-1 rounded-md border border-[#E4E4E7] bg-[#FFFFFF] px-2 text-[11.5px] font-medium text-[#18181B] transition-colors duration-150 hover:border-[#7C3AED]/60 hover:text-[#7C3AED] focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#7C3AED] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:hover:border-[#8B5CF6]/60 dark:hover:text-[#C4B5FD] whitespace-nowrap shrink-0 cursor-pointer"
          >
            <SlidersHorizontal className="h-3 w-3" aria-hidden="true" />
            <span>{variableCount > 0 ? 'Personalizar' : 'Ver completo'}</span>
          </button>
        </div>

        <div className="flex shrink-0 items-center gap-1">
          <button
            type="button"
            onClick={() => onShare(item)}
            aria-label={`Compartilhar link direto do prompt "${item.titulo}"`}
            title={
              isShared ? 'Link copiado!' : 'Compartilhar link deste prompt'
            }
            className={`inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-md border transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#7C3AED] cursor-pointer ${
              isShared
                ? 'border-[#10B981]/50 bg-[#10B981]/12 text-[#059669] dark:text-[#34D399]'
                : 'border-transparent text-[#52525B] hover:border-[#E4E4E7] hover:bg-[#FAFAFC] hover:text-[#7C3AED] dark:text-[#9CA3AF] dark:hover:border-[#2A243D] dark:hover:bg-[#0D0B14] dark:hover:text-[#C4B5FD]'
            }`}
          >
            {isShared ? (
              <Check className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Share2 className="h-3.5 w-3.5" aria-hidden="true" />
            )}
          </button>

          <button
            type="button"
            onClick={() => onToggleFavorite(item.id)}
            aria-label={
              isFavorited
                ? `Remover "${item.titulo}" dos favoritos`
                : `Salvar "${item.titulo}" nos favoritos`
            }
            aria-pressed={isFavorited}
            title={
              isFavorited ? 'Remover dos favoritos' : 'Salvar nos favoritos'
            }
            className={`inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-md border transition-colors duration-150 focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#7C3AED] cursor-pointer ${
              isFavorited
                ? 'border-[#FBBC05]/50 bg-[#FBBC05]/12 text-[#D97706] dark:text-[#FDE047]'
                : 'border-transparent text-[#52525B] hover:border-[#E4E4E7] hover:bg-[#FAFAFC] hover:text-[#D97706] dark:text-[#9CA3AF] dark:hover:border-[#2A243D] dark:hover:bg-[#0D0B14] dark:hover:text-[#FDE047]'
            }`}
          >
            <Star
              className={`h-3.5 w-3.5 ${isFavorited ? 'fill-current' : ''}`}
              aria-hidden="true"
            />
          </button>

          <a
            href={geminiUrl}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={`Abrir "${item.titulo}" no Gemini`}
            title="Abrir no Gemini"
            className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-transparent text-[#52525B] transition-colors hover:border-[#E4E4E7] hover:bg-[#FAFAFC] hover:text-[#1D4ED8] focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-[#4285F4] dark:text-[#9CA3AF] dark:hover:border-[#2A243D] dark:hover:bg-[#0D0B14] dark:hover:text-[#93C5FD]"
          >
            <Sparkles className="h-3.5 w-3.5 text-[#4285F4]" aria-hidden="true" />
            <span className="sr-only">Abrir no Gemini</span>
            <ExternalLink className="sr-only" aria-hidden="true" />
          </a>
        </div>
      </div>
    </article>
  );
}
