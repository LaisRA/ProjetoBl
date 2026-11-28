import {
  ArrowLeft,
  ArrowUpRight,
  Check,
  Copy,
  ExternalLink,
  RotateCcw,
  Search,
  Share2,
  SlidersHorizontal,
  Sparkles,
  Star,
  X,
} from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { LINKS_SOCIAIS } from '../data/posts';
import {
  PROMPT_CATEGORIAS,
  promptsData,
  type PromptCategoria,
  type PromptItem,
} from '../data/prompts';
import { HighlightedPromptText, PromptCard } from './PromptCard';

interface PromptsHubViewProps {
  sharedPromptId?: string;
  onBack: () => void;
  onClearSharedPrompt: () => void;
}

type CategoryFilter = 'Todos' | PromptCategoria | 'Favoritos';
type SortOption = 'recentes' | 'az' | 'variaveis';

const FAVORITES_STORAGE_KEY = 'laisraniele_prompt_favorites';
const GEMINI_APP_URL = 'https://gemini.google.com/app';
const WORKSPACE_AFFILIATE_URL = LINKS_SOCIAIS.workspaceAfiliado;

function normalizeText(value: string): string {
  return value
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
}

function extractVariables(item: PromptItem): string[] {
  if (item.variaveis && item.variaveis.length > 0) {
    return item.variaveis;
  }
  const matches = item.prompt.match(/\[[^\]]+\]/g) ?? [];
  const seen = new Set<string>();
  const unique: string[] = [];
  for (const token of matches) {
    const inner = token.slice(1, -1);
    if (!seen.has(inner)) {
      seen.add(inner);
      unique.push(inner);
    }
  }
  return unique;
}

function buildCustomizedPrompt(
  template: string,
  values: Record<string, string>
): string {
  return template.replace(/\[([^\]]+)\]/g, (full, key: string) => {
    const filled = values[key]?.trim();
    return filled ? filled : full;
  });
}

function isLongField(label: string): boolean {
  const upper = label.toUpperCase();
  return (
    upper.includes('COLE') ||
    upper.includes('DESCREVA') ||
    upper.includes('DADOS') ||
    upper.includes('ANOTAÇÕES') ||
    upper.includes('EX:')
  );
}

async function copyToClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    try {
      const textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.style.position = 'fixed';
      textarea.style.opacity = '0';
      document.body.appendChild(textarea);
      textarea.focus();
      textarea.select();
      document.execCommand('copy');
      document.body.removeChild(textarea);
      return true;
    } catch {
      return false;
    }
  }
}

function WorkspaceAffiliateCard() {
  return (
    <aside
      data-reveal=""
      aria-labelledby="prompts-workspace-banner"
      className="overflow-hidden rounded-xl border border-[#E4E4E7] bg-[#FFFFFF] dark:border-[#2A243D] dark:bg-[#161321]"
    >
      <div aria-hidden="true" className="grid h-[3px] w-full grid-cols-4">
        <span className="bg-[#4285F4]" />
        <span className="bg-[#EA4335]" />
        <span className="bg-[#FBBC05]" />
        <span className="bg-[#34A853]" />
      </div>

      <div className="flex flex-col gap-4 p-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 sm:py-5">
        <div className="max-w-xl">
          <p className="text-[11px] font-medium text-[#7C3AED] dark:text-[#C4B5FD]">
            Indicação oficial · Google Workspace + Gemini
          </p>
          <h2
            id="prompts-workspace-banner"
            className="mt-1 font-display text-base sm:text-lg font-bold tracking-tight text-[#18181B] dark:text-[#F3F4F6]"
          >
            Quer usar o Gemini integrado direto no seu Gmail, Docs e Planilhas?
          </h2>
          <p className="mt-1 text-xs sm:text-sm leading-relaxed text-[#52525B] dark:text-[#9CA3AF]">
            Conheça o Google Workspace com meu link de afiliada e leve esses
            prompts para dentro das ferramentas que você já usa todos os dias.
          </p>
        </div>

        <a
          href={WORKSPACE_AFFILIATE_URL}
          target="_blank"
          rel="noopener noreferrer sponsored"
          className="btn-cta-gradient btn-tactile inline-flex h-10 shrink-0 items-center justify-center gap-2 rounded-xl px-4 text-xs sm:text-sm font-semibold text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#7C3AED] whitespace-nowrap"
        >
          <span>Conhecer o Google Workspace</span>
          <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
        </a>
      </div>
    </aside>
  );
}

interface CustomizeModalProps {
  promptItem: PromptItem;
  onClose: () => void;
}

function CustomizePromptModal({ promptItem, onClose }: CustomizeModalProps) {
  const variables = useMemo(() => extractVariables(promptItem), [promptItem]);

  const [values, setValues] = useState<Record<string, string>>({});
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        onClose();
      }
    };

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    document.addEventListener('keydown', onKeyDown);

    return () => {
      document.body.style.overflow = previousOverflow;
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [onClose]);

  const finalPrompt = useMemo(
    () => buildCustomizedPrompt(promptItem.prompt, values),
    [promptItem.prompt, values]
  );

  const filledCount = variables.filter((v) => values[v]?.trim()).length;

  const handleCopyCustomized = async () => {
    const ok = await copyToClipboard(finalPrompt);
    if (ok) {
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="customize-modal-title"
      className="fixed inset-0 z-50 flex items-end justify-center bg-black/55 p-0 backdrop-blur-xs sm:items-center sm:p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-t-2xl border border-[#E4E4E7] bg-[#FFFFFF] shadow-2xl sm:rounded-2xl dark:border-[#2A243D] dark:bg-[#161321]">
        {/* Modal Header */}
        <div className="flex items-start justify-between gap-4 border-b border-[#E4E4E7] px-5 py-4 sm:px-6 dark:border-[#2A243D]">
          <div>
            <p className="text-xs font-medium text-[#7C3AED] dark:text-[#C4B5FD]">
              Personalizar prompt · {promptItem.ferramenta}
            </p>
            <h2
              id="customize-modal-title"
              className="mt-1 font-display text-lg sm:text-xl font-bold text-[#18181B] dark:text-[#F3F4F6]"
            >
              {promptItem.titulo}
            </h2>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Fechar janela de personalização"
            className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] text-[#52525B] transition-colors hover:text-[#18181B] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#9CA3AF] dark:hover:text-[#F3F4F6] cursor-pointer"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        {/* Modal Scrollable Body */}
        <div className="flex-1 space-y-6 overflow-y-auto px-5 py-5 sm:px-6">
          {/* Variable Form Inputs */}
          {variables.length > 0 && (
            <div>
              <div className="flex items-center justify-between gap-2">
                <p className="text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]">
                  Preencha os campos ({filledCount}/{variables.length})
                </p>
                {filledCount > 0 && (
                  <button
                    type="button"
                    onClick={() => setValues({})}
                    className="inline-flex items-center gap-1 text-xs font-medium text-[#52525B] transition-colors hover:text-[#7C3AED] dark:text-[#9CA3AF] dark:hover:text-[#C4B5FD] cursor-pointer"
                  >
                    <RotateCcw className="h-3 w-3" aria-hidden="true" />
                    <span>Limpar campos</span>
                  </button>
                )}
              </div>

              <div className="mt-3 space-y-3.5">
                {variables.map((variable, index) => {
                  const inputId = `prompt-var-${index}`;
                  const long = isLongField(variable);
                  return (
                    <div key={variable}>
                      <label
                        htmlFor={inputId}
                        className="block font-mono text-xs font-medium text-[#6D28D9] dark:text-[#C4B5FD]"
                      >
                        [{variable}]
                      </label>
                      {long ? (
                        <textarea
                          id={inputId}
                          rows={3}
                          value={values[variable] ?? ''}
                          onChange={(e) =>
                            setValues((prev) => ({
                              ...prev,
                              [variable]: e.target.value,
                            }))
                          }
                          placeholder={`Digite aqui: ${variable.toLowerCase()}...`}
                          className="mt-1.5 w-full rounded-xl border border-[#E4E4E7] bg-[#FAFAFC] px-3.5 py-2.5 text-sm text-[#18181B] placeholder:text-[#52525B]/65 transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:placeholder:text-[#9CA3AF]/60 dark:focus:border-[#8B5CF6]"
                        />
                      ) : (
                        <input
                          id={inputId}
                          type="text"
                          value={values[variable] ?? ''}
                          onChange={(e) =>
                            setValues((prev) => ({
                              ...prev,
                              [variable]: e.target.value,
                            }))
                          }
                          placeholder={`Digite aqui: ${variable.toLowerCase()}...`}
                          className="mt-1.5 h-10 w-full rounded-xl border border-[#E4E4E7] bg-[#FAFAFC] px-3.5 text-sm text-[#18181B] placeholder:text-[#52525B]/65 transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:placeholder:text-[#9CA3AF]/60 dark:focus:border-[#8B5CF6]"
                        />
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Live Preview */}
          <div>
            <p className="text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]">
              Prévia pronta para copiar
            </p>
            <div className="mt-2 max-h-60 overflow-y-auto code-scroll whitespace-pre-line rounded-xl border border-[#E4E4E7] bg-[#FAFAFC] p-4 text-sm leading-relaxed text-[#18181B] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#E5E7EB]">
              <HighlightedPromptText
                text={promptItem.prompt}
                allowedVariables={promptItem.variaveis}
                customValues={values}
              />
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#E4E4E7] bg-[#FAFAFC] px-5 py-4 sm:px-6 dark:border-[#2A243D] dark:bg-[#0D0B14]">
          <a
            href={GEMINI_APP_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex h-10 items-center gap-1.5 rounded-lg border border-[#E4E4E7] bg-[#FFFFFF] px-3.5 text-xs sm:text-sm font-medium text-[#18181B] transition-colors hover:border-[#4285F4]/60 hover:text-[#1D4ED8] dark:border-[#2A243D] dark:bg-[#161321] dark:text-[#F3F4F6] dark:hover:border-[#4285F4]/60 dark:hover:text-[#93C5FD] whitespace-nowrap"
          >
            <Sparkles className="h-3.5 w-3.5 text-[#4285F4]" aria-hidden="true" />
            <span>Abrir no Gemini</span>
            <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
          </a>

          <button
            type="button"
            onClick={handleCopyCustomized}
            className={`inline-flex h-10 items-center gap-2 rounded-lg px-4 text-xs sm:text-sm font-semibold text-white transition-colors duration-150 whitespace-nowrap cursor-pointer ${
              copied
                ? 'bg-[#10B981]'
                : 'bg-[#7C3AED] hover:bg-[#6D28D9] dark:bg-[#8B5CF6] dark:hover:bg-[#7C3AED]'
            }`}
          >
            {copied ? (
              <>
                <Check className="h-4 w-4" aria-hidden="true" />
                <span>Copiado! ✓</span>
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" aria-hidden="true" />
                <span>Copiar prompt personalizado</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export function PromptsHubView({
  sharedPromptId,
  onBack,
  onClearSharedPrompt,
}: PromptsHubViewProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] =
    useState<CategoryFilter>('Todos');
  const [selectedTool, setSelectedTool] = useState<string>('Todos');
  const [selectedTag, setSelectedTag] = useState<string | null>(null);
  const [tagSearch, setTagSearch] = useState('');
  const [onlyFavorites, setOnlyFavorites] = useState(false);
  const [sortBy, setSortBy] = useState<SortOption>('recentes');

  const [favoriteIds, setFavoriteIds] = useState<string[]>(() => {
    if (typeof window === 'undefined') return [];
    try {
      const saved = window.localStorage.getItem(FAVORITES_STORAGE_KEY);
      const parsed = saved ? JSON.parse(saved) : [];
      return Array.isArray(parsed)
        ? parsed.filter((item): item is string => typeof item === 'string')
        : [];
    } catch {
      return [];
    }
  });
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [sharedId, setSharedId] = useState<string | null>(null);
  const [shareToastVisible, setShareToastVisible] = useState(false);
  const shareTimeoutRef = useRef<number | null>(null);
  const [customizingPrompt, setCustomizingPrompt] = useState<PromptItem | null>(
    null
  );

  const sharedPrompt = useMemo(() => {
    if (!sharedPromptId) return null;
    return promptsData.find((item) => item.id === sharedPromptId) ?? null;
  }, [sharedPromptId]);

  const allTools = useMemo(() => {
    const unique = Array.from(new Set(promptsData.map((item) => item.ferramenta)));
    return unique.sort((a, b) => a.localeCompare(b, 'pt-BR'));
  }, []);

  const allTags = useMemo(() => {
    const counts = new Map<string, number>();
    for (const item of promptsData) {
      for (const tag of item.tags) {
        counts.set(tag, (counts.get(tag) ?? 0) + 1);
      }
    }
    return Array.from(counts.keys()).sort((a, b) =>
      a.localeCompare(b, 'pt-BR')
    );
  }, []);

  const visibleSidebarTags = useMemo(() => {
    const q = normalizeText(tagSearch.trim());
    if (!q) return allTags;
    return allTags.filter((tag) => normalizeText(tag).includes(q));
  }, [allTags, tagSearch]);

  useEffect(() => {
    try {
      window.localStorage.setItem(
        FAVORITES_STORAGE_KEY,
        JSON.stringify(favoriteIds)
      );
    } catch {
      // Ignore storage errors
    }
  }, [favoriteIds]);

  useEffect(() => {
    return () => {
      if (shareTimeoutRef.current !== null) {
        window.clearTimeout(shareTimeoutRef.current);
      }
    };
  }, []);

  const toggleFavorite = (id: string) => {
    setFavoriteIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const handleToggleTag = (tag: string) => {
    setSelectedTag((prev) => (prev === tag ? null : tag));
  };

  const handleSelectCategoryChip = (categoria: CategoryFilter) => {
    if (categoria === 'Favoritos') {
      setSelectedCategory('Favoritos');
      setOnlyFavorites(true);
    } else {
      setSelectedCategory(categoria);
      setOnlyFavorites(false);
    }
  };

  const handleToggleOnlyFavorites = () => {
    setOnlyFavorites((prev) => {
      const next = !prev;
      if (next) {
        setSelectedCategory('Favoritos');
      } else if (selectedCategory === 'Favoritos') {
        setSelectedCategory('Todos');
      }
      return next;
    });
  };

  const handleCopyPrompt = async (item: PromptItem) => {
    const ok = await copyToClipboard(item.prompt);
    if (ok) {
      setCopiedId(item.id);
      window.setTimeout(() => {
        setCopiedId((current) => (current === item.id ? null : current));
      }, 2000);
    }
  };

  const handleSharePrompt = async (item: PromptItem) => {
    const directUrl = `${window.location.origin}/prompts/${encodeURIComponent(item.id)}`;
    const ok = await copyToClipboard(directUrl);
    if (ok) {
      setSharedId(item.id);
      setShareToastVisible(true);
      if (shareTimeoutRef.current !== null) {
        window.clearTimeout(shareTimeoutRef.current);
      }
      shareTimeoutRef.current = window.setTimeout(() => {
        setSharedId(null);
        setShareToastVisible(false);
      }, 2500);
    }
  };

  const hasActiveFilters =
    searchQuery.trim() !== '' ||
    selectedCategory !== 'Todos' ||
    selectedTool !== 'Todos' ||
    selectedTag !== null ||
    onlyFavorites ||
    sortBy !== 'recentes';

  const filteredPrompts = useMemo(() => {
    const query = normalizeText(searchQuery.trim());

    const list = promptsData.filter((item) => {
      if (
        sharedPrompt &&
        item.id === sharedPrompt.id &&
        !hasActiveFilters
      ) {
        return false;
      }

      if (onlyFavorites || selectedCategory === 'Favoritos') {
        if (!favoriteIds.includes(item.id)) return false;
      }

      if (
        selectedCategory !== 'Todos' &&
        selectedCategory !== 'Favoritos' &&
        item.categoria !== selectedCategory
      ) {
        return false;
      }

      if (selectedTool !== 'Todos' && item.ferramenta !== selectedTool) {
        return false;
      }

      if (selectedTag && !item.tags.includes(selectedTag)) {
        return false;
      }

      if (!query) return true;

      const haystack = normalizeText(
        `${item.titulo} ${item.descricao} ${item.ferramenta} ${item.categoria} ${item.tags.join(' ')} ${item.prompt}`
      );
      return haystack.includes(query);
    });

    if (sortBy === 'az') {
      return [...list].sort((a, b) => a.titulo.localeCompare(b.titulo, 'pt-BR'));
    }
    if (sortBy === 'variaveis') {
      return [...list].sort(
        (a, b) => extractVariables(b).length - extractVariables(a).length
      );
    }
    return list;
  }, [
    searchQuery,
    selectedCategory,
    selectedTool,
    selectedTag,
    onlyFavorites,
    sortBy,
    favoriteIds,
    sharedPrompt,
    hasActiveFilters,
  ]);

  const resetFilters = () => {
    setSearchQuery('');
    setSelectedCategory('Todos');
    setSelectedTool('Todos');
    setSelectedTag(null);
    setTagSearch('');
    setOnlyFavorites(false);
    setSortBy('recentes');
  };

  const categories: CategoryFilter[] = [
    'Todos',
    ...PROMPT_CATEGORIAS,
    'Favoritos',
  ];

  const firstBatch =
    filteredPrompts.length > 9
      ? filteredPrompts.slice(0, 9)
      : filteredPrompts;
  const secondBatch =
    filteredPrompts.length > 9 ? filteredPrompts.slice(9) : [];

  const renderPromptCard = (item: PromptItem, index: number) => (
    <PromptCard
      key={item.id}
      item={item}
      isFavorited={favoriteIds.includes(item.id)}
      isCopied={copiedId === item.id}
      isShared={sharedId === item.id}
      selectedTag={selectedTag}
      variableCount={extractVariables(item).length}
      geminiUrl={GEMINI_APP_URL}
      revealDelay={`${(index % 3) * 0.08}s`}
      onToggleFavorite={toggleFavorite}
      onShare={handleSharePrompt}
      onCopy={handleCopyPrompt}
      onCustomize={setCustomizingPrompt}
      onSelectTag={handleToggleTag}
    />
  );

  const sharedVariableCount = sharedPrompt
    ? extractVariables(sharedPrompt).length
    : 0;
  const isSharedFavorited = sharedPrompt
    ? favoriteIds.includes(sharedPrompt.id)
    : false;
  const isSharedCopied = sharedPrompt ? copiedId === sharedPrompt.id : false;
  const isSharedLinkCopied = sharedPrompt
    ? sharedId === sharedPrompt.id
    : false;

  return (
    <div className="mx-auto max-w-[1380px] px-4 pt-5 pb-12 sm:px-6 sm:pt-6">
      {/* Back navigation */}
      <div className="mb-3">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex h-8 items-center gap-1.5 text-xs sm:text-sm font-medium text-[#52525B] transition-colors duration-150 hover:text-[#7C3AED] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#7C3AED] dark:text-[#9CA3AF] dark:hover:text-[#C4B5FD] cursor-pointer"
        >
          <ArrowLeft className="h-3.5 w-3.5" aria-hidden="true" />
          <span>Voltar para os tutoriais</span>
        </button>
      </div>

      {/* Shared Prompt Pinned at the Top of the Screen */}
      {sharedPrompt && (
        <section
          aria-labelledby="shared-prompt-heading"
          className="hero-enter hero-delay-1 mb-6 overflow-hidden rounded-2xl border border-[#7C3AED]/45 bg-[#FFFFFF] shadow-sm dark:border-[#8B5CF6]/55 dark:bg-[#161321]"
        >
          <div aria-hidden="true" className="grid h-[3px] w-full grid-cols-4">
            <span className="bg-[#4285F4]" />
            <span className="bg-[#EA4335]" />
            <span className="bg-[#FBBC05]" />
            <span className="bg-[#34A853]" />
          </div>

          <div className="p-4 sm:p-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex min-w-0 flex-wrap items-center gap-1.5 text-xs font-medium">
                <span className="text-[#7C3AED] dark:text-[#C4B5FD]">
                  Prompt compartilhado
                </span>
                <span
                  aria-hidden="true"
                  className="text-[#D4D4D8] dark:text-[#3F3A52]"
                >
                  ·
                </span>
                <span className="text-[#18181B] dark:text-[#F3F4F6]">
                  {sharedPrompt.ferramenta}
                </span>
                <span
                  aria-hidden="true"
                  className="text-[#D4D4D8] dark:text-[#3F3A52]"
                >
                  ·
                </span>
                <span className="text-[#52525B] dark:text-[#9CA3AF]">
                  {sharedPrompt.categoria}
                </span>
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => handleSharePrompt(sharedPrompt)}
                  aria-label={`Copiar link direto do prompt "${sharedPrompt.titulo}"`}
                  title={
                    isSharedLinkCopied
                      ? 'Link copiado!'
                      : 'Compartilhar link deste prompt'
                  }
                  className={`inline-flex h-7 w-7 items-center justify-center rounded-md border transition-colors duration-150 cursor-pointer ${
                    isSharedLinkCopied
                      ? 'border-[#10B981]/50 bg-[#10B981]/12 text-[#059669] dark:text-[#34D399]'
                      : 'border-[#E4E4E7] bg-[#FAFAFC] text-[#52525B] hover:border-[#7C3AED]/60 hover:text-[#7C3AED] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#9CA3AF] dark:hover:text-[#C4B5FD]'
                  }`}
                >
                  {isSharedLinkCopied ? (
                    <Check className="h-3.5 w-3.5" aria-hidden="true" />
                  ) : (
                    <Share2 className="h-3.5 w-3.5" aria-hidden="true" />
                  )}
                </button>

                <button
                  type="button"
                  onClick={() => toggleFavorite(sharedPrompt.id)}
                  aria-label={
                    isSharedFavorited
                      ? `Remover "${sharedPrompt.titulo}" dos favoritos`
                      : `Salvar "${sharedPrompt.titulo}" nos favoritos`
                  }
                  aria-pressed={isSharedFavorited}
                  title={
                    isSharedFavorited
                      ? 'Remover dos favoritos'
                      : 'Salvar nos favoritos'
                  }
                  className={`inline-flex h-7 w-7 items-center justify-center rounded-md border transition-colors duration-150 cursor-pointer ${
                    isSharedFavorited
                      ? 'border-[#FBBC05]/50 bg-[#FBBC05]/12 text-[#D97706] dark:text-[#FDE047]'
                      : 'border-[#E4E4E7] bg-[#FAFAFC] text-[#52525B] hover:border-[#FBBC05]/60 hover:text-[#D97706] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#9CA3AF] dark:hover:text-[#FDE047]'
                  }`}
                >
                  <Star
                    className={`h-3.5 w-3.5 ${isSharedFavorited ? 'fill-current' : ''}`}
                    aria-hidden="true"
                  />
                </button>

                <button
                  type="button"
                  onClick={onClearSharedPrompt}
                  aria-label="Fechar destaque do prompt compartilhado"
                  title="Ver hub completo"
                  className="inline-flex h-7 w-7 items-center justify-center rounded-md border border-[#E4E4E7] bg-[#FAFAFC] text-[#52525B] transition-colors hover:text-[#18181B] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#9CA3AF] dark:hover:text-[#F3F4F6] cursor-pointer"
                >
                  <X className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              </div>
            </div>

            <h2
              id="shared-prompt-heading"
              className="mt-2 font-display text-lg sm:text-xl font-bold leading-snug text-[#18181B] dark:text-[#F3F4F6]"
            >
              {sharedPrompt.titulo}
            </h2>
            <p className="mt-1 text-xs sm:text-sm leading-relaxed text-[#52525B] dark:text-[#9CA3AF]">
              {sharedPrompt.descricao}
            </p>

            <div className="mt-3 max-h-56 overflow-y-auto code-scroll whitespace-pre-line rounded-xl border border-[#E4E4E7] bg-[#FAFAFC] p-3.5 text-xs sm:text-sm leading-relaxed text-[#27272A] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#E5E7EB]">
              <HighlightedPromptText
                text={sharedPrompt.prompt}
                allowedVariables={sharedPrompt.variaveis}
              />
            </div>

            {sharedPrompt.tags.length > 0 && (
              <div className="mt-3 flex flex-wrap items-center gap-1.5">
                {sharedPrompt.tags.map((tag) => (
                  <button
                    key={tag}
                    type="button"
                    onClick={() => handleToggleTag(tag)}
                    className={`inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-medium transition-colors cursor-pointer ${
                      selectedTag === tag
                        ? 'bg-[#7C3AED] text-white dark:bg-[#8B5CF6]'
                        : 'bg-[#EDE9FE]/85 text-[#6D28D9] hover:bg-[#DDD6FE] dark:bg-[#8B5CF6]/18 dark:text-[#C4B5FD] dark:hover:bg-[#8B5CF6]/30'
                    }`}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            )}

            <div className="mt-3.5 flex flex-wrap items-center justify-between gap-2.5 border-t border-[#E4E4E7]/80 pt-3 dark:border-[#2A243D]/80">
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => handleCopyPrompt(sharedPrompt)}
                  className={`inline-flex h-9 items-center gap-1.5 rounded-lg px-4 text-xs sm:text-sm font-semibold text-white transition-colors duration-150 whitespace-nowrap cursor-pointer ${
                    isSharedCopied ? 'bg-[#10B981]' : 'btn-cta-gradient'
                  }`}
                >
                  {isSharedCopied ? (
                    <>
                      <Check className="h-4 w-4" aria-hidden="true" />
                      <span>Copiado! ✓</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-4 w-4" aria-hidden="true" />
                      <span>Copiar prompt</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={() => setCustomizingPrompt(sharedPrompt)}
                  className="inline-flex h-9 items-center gap-1.5 rounded-lg border border-[#E4E4E7] bg-[#FFFFFF] px-3.5 text-xs sm:text-sm font-medium text-[#18181B] transition-colors hover:border-[#7C3AED]/60 hover:text-[#7C3AED] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:hover:border-[#8B5CF6]/60 dark:hover:text-[#C4B5FD] whitespace-nowrap cursor-pointer"
                >
                  <SlidersHorizontal className="h-3.5 w-3.5" aria-hidden="true" />
                  <span>
                    {sharedVariableCount > 0 ? 'Personalizar' : 'Ver completo'}
                  </span>
                </button>
              </div>

              <a
                href={GEMINI_APP_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="btn-tactile inline-flex h-9 items-center gap-1.5 rounded-lg border border-[#E4E4E7] bg-[#FFFFFF] px-3 text-xs sm:text-sm font-medium text-[#18181B] transition-colors hover:border-[#4285F4]/60 hover:text-[#1D4ED8] dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:hover:border-[#4285F4]/60 dark:hover:text-[#93C5FD] whitespace-nowrap"
              >
                <Sparkles className="h-3.5 w-3.5 text-[#4285F4]" aria-hidden="true" />
                <span>Abrir no Gemini</span>
                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              </a>
            </div>
          </div>
        </section>
      )}

      {/* Top Directory Header Bar (Title + Count + Subtitle) */}
      <section className="hero-enter hero-delay-1 flex flex-col gap-1.5 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <div className="flex flex-wrap items-baseline gap-2.5">
            <h1 className="font-display text-2xl sm:text-[28px] font-bold leading-tight tracking-tight text-[#18181B] dark:text-[#F3F4F6]">
              Hub de Prompts
            </h1>
            <span className="text-xs sm:text-sm font-medium text-[#71717A] tabular-nums dark:text-[#9CA3AF]">
              {filteredPrompts.length}{' '}
              {filteredPrompts.length === 1 ? 'encontrado' : 'encontrados'}
            </span>
          </div>
          <p className="mt-1 text-xs sm:text-sm text-[#52525B] dark:text-[#9CA3AF]">
            Prompts prontos para copiar, personalizar e colar no Gemini, Google
            Planilhas, Docs, Gmail e Apps Script.
          </p>
        </div>

        <a
          href={GEMINI_APP_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="hidden lg:inline-flex h-9 items-center gap-1.5 rounded-lg border border-[#E4E4E7] bg-[#FFFFFF] px-3.5 text-xs font-semibold text-[#18181B] transition-colors hover:border-[#7C3AED]/60 hover:text-[#7C3AED] dark:border-[#2A243D] dark:bg-[#161321] dark:text-[#F3F4F6] dark:hover:border-[#8B5CF6]/60 dark:hover:text-[#C4B5FD] whitespace-nowrap shrink-0"
        >
          <Sparkles className="h-3.5 w-3.5 text-[#7C3AED] dark:text-[#C4B5FD]" aria-hidden="true" />
          <span>Abrir Gemini</span>
          <ExternalLink className="h-3 w-3 opacity-75" aria-hidden="true" />
        </a>
      </section>

      {/* Full-Width Horizontal Category Strip */}
      <section
        aria-label="Categorias de prompts"
        className="hero-enter hero-delay-2 mt-4"
      >
        <div
          role="tablist"
          aria-label="Filtrar prompts por categoria"
          className="no-scrollbar flex flex-nowrap items-center gap-2 overflow-x-auto pb-1 lg:flex-wrap lg:overflow-visible lg:pb-0"
        >
          {categories.map((categoria) => {
            const isActive =
              categoria === 'Favoritos'
                ? onlyFavorites || selectedCategory === 'Favoritos'
                : !onlyFavorites && selectedCategory === categoria;
            const isFavTab = categoria === 'Favoritos';
            const displayLabel =
              categoria === 'Todos' ? 'Todas as Categorias' : categoria;

            return (
              <button
                key={categoria}
                type="button"
                role="tab"
                aria-selected={isActive}
                onClick={() => handleSelectCategoryChip(categoria)}
                className={`inline-flex h-8 items-center gap-1.5 rounded-full px-3.5 text-xs font-medium transition-colors duration-150 whitespace-nowrap shrink-0 cursor-pointer ${
                  isActive
                    ? 'bg-[#7C3AED] text-white shadow-xs dark:bg-[#8B5CF6]'
                    : 'border border-[#E4E4E7] bg-[#FFFFFF] text-[#3F3F46] hover:border-[#7C3AED]/50 hover:text-[#18181B] dark:border-[#2A243D] dark:bg-[#161321] dark:text-[#D4D4D8] dark:hover:border-[#8B5CF6]/60 dark:hover:text-[#F3F4F6]'
                }`}
              >
                {isFavTab && (
                  <Star
                    className={`h-3 w-3 ${
                      isActive
                        ? 'fill-white text-white'
                        : 'text-[#D97706] dark:text-[#FDE047]'
                    }`}
                    aria-hidden="true"
                  />
                )}
                <span>{displayLabel}</span>
                {isFavTab && favoriteIds.length > 0 && (
                  <span className="tabular-nums opacity-85">
                    ({favoriteIds.length})
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </section>

      {/* Mobile-Only Search Bar */}
      <section
        aria-label="Busca mobile de prompts"
        className="mt-3 lg:hidden"
      >
        <div className="relative">
          <Search
            className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#52525B] dark:text-[#9CA3AF]"
            aria-hidden="true"
          />
          <input
            type="search"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Buscar prompt, fórmula ou tema..."
            aria-label="Buscar prompts por título, ferramenta ou palavra-chave"
            className="h-10 w-full rounded-xl border border-[#E4E4E7] bg-[#FFFFFF] pr-10 pl-10 text-sm text-[#18181B] placeholder:text-[#52525B]/75 transition-colors focus:border-[#7C3AED] focus:outline-none dark:border-[#2A243D] dark:bg-[#161321] dark:text-[#F3F4F6] dark:placeholder:text-[#9CA3AF]/75 dark:focus:border-[#8B5CF6]"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => setSearchQuery('')}
              aria-label="Limpar busca de prompts"
              className="absolute top-1/2 right-2.5 inline-flex h-7 w-7 -translate-y-1/2 items-center justify-center rounded-md text-[#52525B] hover:bg-[#FAFAFC] hover:text-[#18181B] dark:text-[#9CA3AF] dark:hover:bg-[#0D0B14] dark:hover:text-[#F3F4F6] cursor-pointer"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          )}
        </div>
      </section>

      {/* Desktop 2-Column Directory Layout (Left Sidebar + 3-Column Prompt Grid) */}
      <div className="mt-5 lg:grid lg:grid-cols-[252px_minmax(0,1fr)] lg:items-start lg:gap-6">
        {/* Desktop Left Filter Sidebar */}
        <aside
          aria-label="Filtros laterais do Hub de Prompts"
          className="hidden lg:block lg:sticky lg:top-20"
        >
          <div className="rounded-xl border border-[#E4E4E7] bg-[#FFFFFF] p-4 dark:border-[#2A243D] dark:bg-[#161321]">
            {/* Sidebar Header */}
            <div className="flex items-center justify-between gap-2 pb-3 border-b border-[#E4E4E7]/80 dark:border-[#2A243D]/80">
              <span className="text-[11px] font-semibold tracking-wider text-[#71717A] dark:text-[#9CA3AF]">
                FILTROS
              </span>
              {hasActiveFilters && (
                <button
                  type="button"
                  onClick={resetFilters}
                  className="inline-flex items-center gap-1 text-xs font-medium text-[#52525B] transition-colors hover:text-[#7C3AED] dark:text-[#9CA3AF] dark:hover:text-[#C4B5FD] cursor-pointer"
                >
                  <X className="h-3 w-3" aria-hidden="true" />
                  <span>Limpar</span>
                </button>
              )}
            </div>

            <div className="mt-3.5 space-y-4">
              {/* Search */}
              <div>
                <label
                  htmlFor="desktop-prompt-search"
                  className="block text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]"
                >
                  Buscar
                </label>
                <div className="relative mt-1.5">
                  <input
                    id="desktop-prompt-search"
                    type="search"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Buscar prompts..."
                    className="h-9 w-full rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] pr-8 pl-3 text-xs text-[#18181B] placeholder:text-[#71717A] transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:placeholder:text-[#9CA3AF]/75 dark:focus:border-[#8B5CF6]"
                  />
                  {searchQuery && (
                    <button
                      type="button"
                      onClick={() => setSearchQuery('')}
                      aria-label="Limpar busca"
                      className="absolute top-1/2 right-2 -translate-y-1/2 text-[#71717A] hover:text-[#18181B] dark:text-[#9CA3AF] dark:hover:text-[#F3F4F6] cursor-pointer"
                    >
                      <X className="h-3.5 w-3.5" aria-hidden="true" />
                    </button>
                  )}
                </div>
              </div>

              {/* Favorites Toggle */}
              <div className="flex items-center justify-between gap-2 pt-0.5">
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-[#18181B] dark:text-[#F3F4F6]">
                  <Star
                    className="h-3.5 w-3.5 text-[#D97706] dark:text-[#FDE047]"
                    aria-hidden="true"
                  />
                  <span>Somente favoritos</span>
                </span>
                <button
                  type="button"
                  role="switch"
                  aria-checked={onlyFavorites}
                  aria-label="Mostrar somente prompts favoritos"
                  onClick={handleToggleOnlyFavorites}
                  className={`relative inline-flex h-5 w-9 shrink-0 items-center rounded-full transition-colors duration-150 cursor-pointer ${
                    onlyFavorites
                      ? 'bg-[#7C3AED] dark:bg-[#8B5CF6]'
                      : 'bg-[#E4E4E7] dark:bg-[#2A243D]'
                  }`}
                >
                  <span
                    className={`inline-block h-3.5 w-3.5 rounded-full bg-white shadow-xs transition-transform duration-150 ${
                      onlyFavorites ? 'translate-x-4.5' : 'translate-x-1'
                    }`}
                  />
                </button>
              </div>

              {/* Tool Filter Select */}
              <div>
                <label
                  htmlFor="desktop-tool-filter"
                  className="block text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]"
                >
                  Ferramenta
                </label>
                <select
                  id="desktop-tool-filter"
                  value={selectedTool}
                  onChange={(e) => setSelectedTool(e.target.value)}
                  className="mt-1.5 h-9 w-full rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] px-2.5 text-xs text-[#18181B] transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:focus:border-[#8B5CF6] cursor-pointer"
                >
                  <option value="Todos">Todos</option>
                  {allTools.map((tool) => (
                    <option key={tool} value={tool}>
                      {tool}
                    </option>
                  ))}
                </select>
              </div>

              {/* Category Filter Select */}
              <div>
                <label
                  htmlFor="desktop-category-filter"
                  className="block text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]"
                >
                  Categoria
                </label>
                <select
                  id="desktop-category-filter"
                  value={
                    selectedCategory === 'Favoritos' ? 'Todos' : selectedCategory
                  }
                  onChange={(e) => {
                    setOnlyFavorites(false);
                    setSelectedCategory(e.target.value as CategoryFilter);
                  }}
                  className="mt-1.5 h-9 w-full rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] px-2.5 text-xs text-[#18181B] transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:focus:border-[#8B5CF6] cursor-pointer"
                >
                  <option value="Todos">Todos</option>
                  {PROMPT_CATEGORIAS.map((cat) => (
                    <option key={cat} value={cat}>
                      {cat}
                    </option>
                  ))}
                </select>
              </div>

              {/* Sort Select */}
              <div>
                <label
                  htmlFor="desktop-sort-filter"
                  className="block text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]"
                >
                  Ordenar por
                </label>
                <select
                  id="desktop-sort-filter"
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value as SortOption)}
                  className="mt-1.5 h-9 w-full rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] px-2.5 text-xs text-[#18181B] transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:focus:border-[#8B5CF6] cursor-pointer"
                >
                  <option value="recentes">Mais Recentes</option>
                  <option value="az">Ordem Alfabética (A–Z)</option>
                  <option value="variaveis">Mais Personalizáveis</option>
                </select>
              </div>

              {/* Tags Filter Cloud */}
              <div className="pt-1 border-t border-[#E4E4E7]/80 dark:border-[#2A243D]/80">
                <label
                  htmlFor="desktop-tag-search"
                  className="block text-xs font-semibold text-[#18181B] dark:text-[#F3F4F6]"
                >
                  Tags
                </label>
                <div className="relative mt-1.5">
                  <Search
                    className="pointer-events-none absolute top-1/2 left-2.5 h-3.5 w-3.5 -translate-y-1/2 text-[#71717A] dark:text-[#9CA3AF]"
                    aria-hidden="true"
                  />
                  <input
                    id="desktop-tag-search"
                    type="search"
                    value={tagSearch}
                    onChange={(e) => setTagSearch(e.target.value)}
                    placeholder="Pesquisar tags..."
                    className="h-8 w-full rounded-lg border border-[#E4E4E7] bg-[#FAFAFC] pr-2.5 pl-8 text-xs text-[#18181B] placeholder:text-[#71717A] transition-colors focus:border-[#7C3AED] focus:bg-[#FFFFFF] focus:outline-none dark:border-[#2A243D] dark:bg-[#0D0B14] dark:text-[#F3F4F6] dark:placeholder:text-[#9CA3AF]/75 dark:focus:border-[#8B5CF6]"
                  />
                </div>

                <div className="code-scroll mt-2.5 flex max-h-56 flex-wrap gap-1.5 overflow-y-auto pr-1">
                  {visibleSidebarTags.length > 0 ? (
                    visibleSidebarTags.map((tag) => {
                      const isSelected = selectedTag === tag;
                      return (
                        <button
                          key={tag}
                          type="button"
                          onClick={() => handleToggleTag(tag)}
                          aria-pressed={isSelected}
                          className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-medium transition-colors duration-150 cursor-pointer ${
                            isSelected
                              ? 'border-[#7C3AED] bg-[#7C3AED] text-white dark:border-[#8B5CF6] dark:bg-[#8B5CF6]'
                              : 'border-[#DDD6FE] bg-[#F5F3FF] text-[#6D28D9] hover:border-[#7C3AED]/60 hover:bg-[#EDE9FE] dark:border-[#8B5CF6]/30 dark:bg-[#8B5CF6]/12 dark:text-[#C4B5FD] dark:hover:bg-[#8B5CF6]/25'
                          }`}
                        >
                          {tag}
                        </button>
                      );
                    })
                  ) : (
                    <p className="text-[11px] text-[#71717A] dark:text-[#9CA3AF]">
                      Nenhuma tag encontrada.
                    </p>
                  )}
                </div>
              </div>
            </div>
          </div>
        </aside>

        {/* Main Right Column: Active Filter Bar + 3-Column Card Grid */}
        <section aria-label="Lista de prompts" className="min-w-0 space-y-5">
          {/* Active Tag / Tool Indicator */}
          {(selectedTag || selectedTool !== 'Todos') && (
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="text-[#52525B] dark:text-[#9CA3AF]">
                Filtrando por:
              </span>
              {selectedTag && (
                <button
                  type="button"
                  onClick={() => setSelectedTag(null)}
                  className="inline-flex items-center gap-1 rounded-md bg-[#7C3AED] px-2.5 py-1 text-[11px] font-medium text-white transition-colors hover:bg-[#6D28D9] dark:bg-[#8B5CF6] cursor-pointer"
                >
                  <span>Tag: {selectedTag}</span>
                  <X className="h-3 w-3" aria-hidden="true" />
                </button>
              )}
              {selectedTool !== 'Todos' && (
                <button
                  type="button"
                  onClick={() => setSelectedTool('Todos')}
                  className="inline-flex items-center gap-1 rounded-md border border-[#E4E4E7] bg-[#FFFFFF] px-2.5 py-1 text-[11px] font-medium text-[#18181B] transition-colors hover:border-[#7C3AED]/60 dark:border-[#2A243D] dark:bg-[#161321] dark:text-[#F3F4F6] cursor-pointer"
                >
                  <span>Ferramenta: {selectedTool}</span>
                  <X className="h-3 w-3" aria-hidden="true" />
                </button>
              )}
            </div>
          )}

          {filteredPrompts.length > 0 ? (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {firstBatch.map(renderPromptCard)}
              </div>

              {/* Discreet Affiliate Banner */}
              <WorkspaceAffiliateCard />

              {secondBatch.length > 0 && (
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
                  {secondBatch.map(renderPromptCard)}
                </div>
              )}

              <p className="pt-2 text-center text-xs text-[#71717A] dark:text-[#9CA3AF]">
                Você chegou ao fim da lista
              </p>
            </>
          ) : (
            <>
              <div className="rounded-xl border border-[#E4E4E7] bg-[#FFFFFF] px-6 py-12 text-center dark:border-[#2A243D] dark:bg-[#161321]">
                <p className="font-display text-lg font-semibold text-[#18181B] dark:text-[#F3F4F6]">
                  {(onlyFavorites || selectedCategory === 'Favoritos') &&
                  !searchQuery &&
                  !selectedTag
                    ? 'Você ainda não salvou nenhum prompt nos favoritos.'
                    : 'Nenhum prompt encontrado para essa combinação de filtros.'}
                </p>
                <p className="mt-2 text-sm text-[#52525B] dark:text-[#9CA3AF]">
                  {(onlyFavorites || selectedCategory === 'Favoritos') &&
                  !searchQuery &&
                  !selectedTag
                    ? 'Clique no ícone de estrela em qualquer card para guardar seus prompts preferidos aqui.'
                    : 'Tente buscar por “fórmula”, “fluxo de caixa”, “Gmail”, “Apps Script” ou limpe os filtros.'}
                </p>
                <button
                  type="button"
                  onClick={resetFilters}
                  className="mt-5 inline-flex h-10 items-center rounded-lg bg-[#7C3AED] px-4 text-sm font-medium text-white transition-colors hover:bg-[#6D28D9] dark:bg-[#8B5CF6] dark:hover:bg-[#7C3AED] cursor-pointer"
                >
                  {(onlyFavorites || selectedCategory === 'Favoritos') &&
                  !searchQuery &&
                  !selectedTag
                    ? 'Ver todos os prompts'
                    : 'Limpar filtros'}
                </button>
              </div>

              <WorkspaceAffiliateCard />
            </>
          )}
        </section>
      </div>

      {/* Personalizar Modal */}
      {customizingPrompt && (
        <CustomizePromptModal
          promptItem={customizingPrompt}
          onClose={() => setCustomizingPrompt(null)}
        />
      )}

      {/* Floating toast confirming direct prompt link copied */}
      <div
        role="status"
        aria-live="polite"
        aria-atomic="true"
        className={`pointer-events-none fixed bottom-6 left-1/2 z-50 -translate-x-1/2 transition-[transform,opacity] duration-200 ease-out ${
          shareToastVisible
            ? 'translate-y-0 opacity-100'
            : 'translate-y-3 opacity-0'
        }`}
      >
        {shareToastVisible && (
          <div className="inline-flex items-center gap-2 rounded-xl border border-[#10B981]/30 bg-[#18181B] px-4 py-2.5 text-sm font-medium text-white shadow-lg dark:border-[#10B981]/40 dark:bg-[#1E1A2E]">
            <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-[#10B981] text-white">
              <Check className="h-3 w-3" aria-hidden="true" />
            </span>
            <span>Link do prompt copiado!</span>
          </div>
        )}
      </div>
    </div>
  );
}
