import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import client from '../api/client';

const CATEGORY_ORDER = ['demo', 'data_diagnosis', 'strategy_generation', 'customer_reasoning'];
const DIFFICULTY_OPTIONS = [
  { id: 'all', label: 'All Difficulties' },
  { id: 'easy', label: 'Easy' },
  { id: 'medium', label: 'Medium' },
  { id: 'hard', label: 'Hard' },
];

const CATEGORY_META = {
  demo: {
    label: 'Demo Case Studies',
    description: 'Featured guided case study to explore how PromptBench evaluates AI collaboration.',
    badgeClass: 'bg-teal-50 text-teal-700 border-teal-200',
    accentBorder: 'border-teal-200 bg-teal-50/30',
  },
  data_diagnosis: {
    label: 'Data Diagnosis',
    description: 'Analyze operational metrics, cohorts, and logs to isolate true root causes from red herrings.',
    badgeClass: 'bg-blue-50 text-blue-700 border-blue-200',
    accentBorder: 'border-slate-200 bg-white',
  },
  strategy_generation: {
    label: 'Strategy Generation',
    description: 'Evaluate market entry, pricing, platform transitions, and competitive trade-offs.',
    badgeClass: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    accentBorder: 'border-slate-200 bg-white',
  },
  customer_reasoning: {
    label: 'Customer Reasoning',
    description: 'Navigate high-stakes escalations, retention risks, and stakeholder communication.',
    badgeClass: 'bg-violet-50 text-violet-700 border-violet-200',
    accentBorder: 'border-slate-200 bg-white',
  },
};

const FALLBACK_DESCRIPTIONS = {
  'Sudden Churn Spike': 'Analyze monthly SaaS user logs and cancel reasons to solve a drop in metrics.',
  'New Market Entry': 'Select the ideal international launch territory comparing Germany and Brazil.',
  'Angry Customer Escalation': 'Resolve a high-value customer double-billing incident gracefully.',
  'Sales Decline Diagnosis': 'Identify why an e-commerce platform sales collapsed by 15% in Q3.',
  'Product Launch Strategy': 'Draft the launch timeline, pricing model, and customer segments.',
};

const isDemoCase = (q) =>
  q.slug === 'sudden-churn-spike' || q.title === 'Sudden Churn Spike Investigation';

const getDisplayCategory = (q) => (isDemoCase(q) ? 'demo' : q.category);

const normalizeDifficulty = (diff) => (diff || '').trim().toLowerCase();

export default function QuestionList() {
  const [questions, setQuestions] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [activeFilter, setActiveFilter] = useState('all');
  const [difficultyFilter, setDifficultyFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedSections, setExpandedSections] = useState({
    demo: true,
    data_diagnosis: false,
    strategy_generation: false,
    customer_reasoning: false,
  });
  const navigate = useNavigate();

  useEffect(() => {
    const fetchQuestions = async () => {
      try {
        const response = await client.get('/questions');
        setQuestions(response.data);
      } catch (err) {
        setError('Something went wrong. Please try again.');
      } finally {
        setLoading(false);
      }
    };
    fetchQuestions();
  }, []);

  const handleStartCase = async (questionId) => {
    try {
      const response = await client.post('/submissions', { question_id: questionId });
      const submissionId = response.data.submission_id;
      navigate(`/case/${submissionId}`);
    } catch (err) {
      setError('Something went wrong. Please try again.');
    }
  };

  const getDifficultyBadgeColor = (diff) => {
    switch (normalizeDifficulty(diff)) {
      case 'easy':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'medium':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'hard':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      default:
        return 'bg-slate-50 text-slate-700 border-slate-200';
    }
  };

  const getDifficultyPillActiveClass = (diffId) => {
    switch (diffId) {
      case 'easy':
        return 'bg-emerald-600 text-white border-emerald-600 shadow-sm';
      case 'medium':
        return 'bg-amber-600 text-white border-amber-600 shadow-sm';
      case 'hard':
        return 'bg-rose-600 text-white border-rose-600 shadow-sm';
      default:
        return 'bg-slate-800 text-white border-slate-800 shadow-sm';
    }
  };

  const getCategoryLabel = (cat) => CATEGORY_META[cat]?.label || cat;

  const getCategoryBadgeColor = (cat) =>
    CATEGORY_META[cat]?.badgeClass || 'bg-slate-50 text-slate-700 border-slate-200';

  const getCardDescription = (q) => {
    if (q.summary) return q.summary;
    if (FALLBACK_DESCRIPTIONS[q.title]) return FALLBACK_DESCRIPTIONS[q.title];
    const catLabel = getCategoryLabel(q.category).toLowerCase();
    return `Practice ${catLabel} reasoning by collaborating with the AI assistant on this ${normalizeDifficulty(q.difficulty)} case.`;
  };

  const searchFilteredQuestions = useMemo(() => {
    const normalizedQuery = searchQuery.trim().toLowerCase();
    if (!normalizedQuery) return questions;
    return questions.filter(
      (q) =>
        q.title.toLowerCase().includes(normalizedQuery) ||
        (q.summary && q.summary.toLowerCase().includes(normalizedQuery)) ||
        normalizeDifficulty(q.difficulty).includes(normalizedQuery) ||
        getCategoryLabel(getDisplayCategory(q)).toLowerCase().includes(normalizedQuery)
    );
  }, [questions, searchQuery]);

  const groupedQuestions = useMemo(() => {
    const filtered =
      difficultyFilter === 'all'
        ? searchFilteredQuestions
        : searchFilteredQuestions.filter(
            (q) => normalizeDifficulty(q.difficulty) === difficultyFilter
          );

    const groups = {};
    for (const q of filtered) {
      const cat = getDisplayCategory(q);
      if (!groups[cat]) groups[cat] = [];
      groups[cat].push(q);
    }
    return groups;
  }, [searchFilteredQuestions, difficultyFilter]);

  const categoryCounts = useMemo(() => {
    const base =
      difficultyFilter === 'all'
        ? searchFilteredQuestions
        : searchFilteredQuestions.filter(
            (q) => normalizeDifficulty(q.difficulty) === difficultyFilter
          );
    const counts = { all: base.length };
    for (const q of base) {
      const cat = getDisplayCategory(q);
      counts[cat] = (counts[cat] || 0) + 1;
    }
    return counts;
  }, [searchFilteredQuestions, difficultyFilter]);

  const difficultyCounts = useMemo(() => {
    const base =
      activeFilter === 'all'
        ? searchFilteredQuestions
        : searchFilteredQuestions.filter((q) => getDisplayCategory(q) === activeFilter);
    const counts = { all: base.length, easy: 0, medium: 0, hard: 0 };
    for (const q of base) {
      const d = normalizeDifficulty(q.difficulty);
      if (d in counts) counts[d] += 1;
    }
    return counts;
  }, [searchFilteredQuestions, activeFilter]);

  const allCategoryPresence = useMemo(() => {
    const counts = {};
    for (const q of questions) {
      const cat = getDisplayCategory(q);
      counts[cat] = (counts[cat] || 0) + 1;
    }
    return counts;
  }, [questions]);

  const orderedCategories = useMemo(() => {
    const present = Object.keys(groupedQuestions);
    const known = CATEGORY_ORDER.filter((cat) => present.includes(cat));
    const extra = present.filter((cat) => !CATEGORY_ORDER.includes(cat));
    const allOrdered = [...known, ...extra];
    return activeFilter === 'all'
      ? allOrdered
      : allOrdered.filter((cat) => cat === activeFilter);
  }, [groupedQuestions, activeFilter]);

  const toggleSection = (cat) => {
    setExpandedSections((prev) => ({ ...prev, [cat]: !prev[cat] }));
  };

  const allExpanded = orderedCategories.every((cat) => expandedSections[cat]);

  const handleToggleAll = () => {
    const nextState = !allExpanded;
    const updated = { ...expandedSections };
    for (const cat of orderedCategories) {
      updated[cat] = nextState;
    }
    setExpandedSections(updated);
  };

  const handleResetFilters = () => {
    setActiveFilter('all');
    setDifficultyFilter('all');
    setSearchQuery('');
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-20">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
        <span className="ml-3 text-slate-600 font-medium">Loading cases...</span>
      </div>
    );
  }

  const filterTabs = [
    { id: 'all', label: 'All Categories' },
    ...CATEGORY_ORDER.filter((cat) => (allCategoryPresence[cat] || 0) > 0).map((cat) => ({
      id: cat,
      label: getCategoryLabel(cat),
    })),
  ];

  const isSearching = searchQuery.trim().length > 0;
  const hasActiveDifficultyFilter = difficultyFilter !== 'all';

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-extrabold text-slate-800 tracking-tight">AI Case Studies</h1>
        <p className="text-slate-500 mt-2">
          Select a case study to practice collaborating with an AI partner. We will evaluate how well you leverage the assistant to formulate your final recommendation.
        </p>
      </div>

      {error && (
        <div className="bg-red-50 text-red-700 p-4 rounded-xl border border-red-200 text-sm mb-6">
          {error}
        </div>
      )}

      {/* Filter Tabs, Difficulty Filter & Search */}
      <div className="space-y-4 mb-8 pb-4 border-b border-slate-200">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex flex-wrap gap-2">
            {filterTabs.map((tab) => {
              const count = categoryCounts[tab.id] || 0;
              const isActive = activeFilter === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveFilter(tab.id)}
                  className={`px-3.5 py-1.5 rounded-full text-sm font-semibold transition border ${
                    isActive
                      ? 'bg-slate-800 text-white border-slate-800 shadow-sm'
                      : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50 hover:text-slate-800'
                  }`}
                >
                  {tab.label}
                  <span
                    className={`ml-2 px-1.5 py-0.5 text-xs rounded-full ${
                      isActive ? 'bg-slate-700 text-slate-100' : 'bg-slate-100 text-slate-600'
                    }`}
                  >
                    {count}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="flex items-center gap-3">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search case studies..."
              className="w-full md:w-64 px-3.5 py-1.5 text-sm bg-white border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
            {activeFilter === 'all' && orderedCategories.length > 1 && !isSearching && !hasActiveDifficultyFilter && (
              <button
                onClick={handleToggleAll}
                className="whitespace-nowrap text-xs font-semibold text-slate-600 hover:text-slate-900 px-3 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 transition"
              >
                {allExpanded ? 'Collapse All' : 'Expand All'}
              </button>
            )}
          </div>
        </div>

        {/* Difficulty Filter Row */}
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 mr-1">
            Difficulty:
          </span>
          {DIFFICULTY_OPTIONS.map((opt) => {
            const count = difficultyCounts[opt.id] || 0;
            const isActive = difficultyFilter === opt.id;
            return (
              <button
                key={opt.id}
                onClick={() => setDifficultyFilter(opt.id)}
                className={`px-3 py-1 rounded-full text-xs font-semibold transition border ${
                  isActive
                    ? getDifficultyPillActiveClass(opt.id)
                    : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50 hover:text-slate-800'
                }`}
              >
                {opt.label}
                <span
                  className={`ml-1.5 px-1.5 py-0.5 text-[11px] rounded-full ${
                    isActive ? 'bg-black/20 text-white' : 'bg-slate-100 text-slate-600'
                  }`}
                >
                  {count}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {orderedCategories.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-12 text-center shadow-sm">
          <p className="text-slate-600 font-semibold text-lg">No matching case studies found.</p>
          <p className="text-slate-400 text-sm mt-1">
            Try adjusting your category, difficulty, or search filters.
          </p>
          {(activeFilter !== 'all' || hasActiveDifficultyFilter || isSearching) && (
            <button
              onClick={handleResetFilters}
              className="mt-4 px-4 py-2 text-sm font-semibold text-white bg-slate-800 hover:bg-slate-900 rounded-lg transition"
            >
              Reset Filters
            </button>
          )}
        </div>
      ) : (
        <div className="space-y-6">
          {orderedCategories.map((cat) => {
            const items = groupedQuestions[cat] || [];
            const meta = CATEGORY_META[cat] || {
              label: cat,
              description: '',
              accentBorder: 'border-slate-200 bg-white',
            };
            const isExpanded =
              activeFilter !== 'all' ||
              hasActiveDifficultyFilter ||
              isSearching ||
              !!expandedSections[cat];

            return (
              <section
                key={cat}
                className={`rounded-2xl border p-5 transition ${meta.accentBorder}`}
              >
                <div className="flex items-center justify-between gap-4">
                  <button
                    type="button"
                    onClick={() =>
                      activeFilter === 'all' &&
                      !hasActiveDifficultyFilter &&
                      !isSearching &&
                      toggleSection(cat)
                    }
                    className={`flex items-center gap-3 text-left flex-1 ${
                      activeFilter === 'all' && !hasActiveDifficultyFilter && !isSearching
                        ? 'cursor-pointer'
                        : 'cursor-default'
                    }`}
                  >
                    <div>
                      <div className="flex items-center gap-2.5">
                        <h2 className="text-xl font-bold text-slate-800">{meta.label}</h2>
                        {cat === 'demo' && (
                          <span className="px-2 py-0.5 text-xs font-bold uppercase tracking-wide rounded-full bg-teal-600 text-white">
                            Demo
                          </span>
                        )}
                        <span className="px-2.5 py-0.5 text-xs font-semibold rounded-full bg-slate-100 text-slate-600">
                          {items.length} {items.length === 1 ? 'case' : 'cases'}
                        </span>
                      </div>
                      {meta.description && (
                        <p className="text-sm text-slate-500 mt-1">{meta.description}</p>
                      )}
                    </div>
                  </button>

                  {activeFilter === 'all' && !hasActiveDifficultyFilter && !isSearching && (
                    <button
                      type="button"
                      onClick={() => toggleSection(cat)}
                      className="px-3 py-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition"
                    >
                      {isExpanded ? 'Hide' : 'Show'}
                    </button>
                  )}
                </div>

                {isExpanded && (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mt-5">
                    {items.map((q) => (
                      <div
                        key={q.id}
                        className="bg-white rounded-xl border border-slate-200 p-6 flex flex-col justify-between shadow-sm hover:shadow transition duration-200"
                      >
                        <div>
                          <div className="flex flex-wrap gap-2 mb-3">
                            <span
                              className={`px-2.5 py-0.5 text-xs font-semibold rounded-full border ${getDifficultyBadgeColor(
                                q.difficulty
                              )}`}
                            >
                              {normalizeDifficulty(q.difficulty).toUpperCase()}
                            </span>
                            <span
                              className={`px-2.5 py-0.5 text-xs font-semibold rounded-full border ${getCategoryBadgeColor(
                                getDisplayCategory(q)
                              )}`}
                            >
                              {cat === 'demo' ? 'Demo Case' : getCategoryLabel(q.category)}
                            </span>
                          </div>
                          <h3 className="text-lg font-bold text-slate-800 mb-2">{q.title}</h3>
                          <p className="text-slate-500 text-sm line-clamp-3 mb-6">
                            {getCardDescription(q)}
                          </p>
                        </div>

                        <button
                          onClick={() => handleStartCase(q.id)}
                          className="w-full py-2 bg-slate-800 hover:bg-slate-900 text-white font-semibold rounded-lg text-sm transition duration-200 shadow-sm"
                        >
                          Start Practice Case
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
