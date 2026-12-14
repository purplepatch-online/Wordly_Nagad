import wordlyImg from '../../components/BannerPart3/img/v2/wordly.jpeg';
import spellingBeeImg from '../../components/BannerPart3/img/v2/spellingBee.jpeg';
import memoryMatchImg from '../../components/BannerPart3/img/v2/memoryMatch.jpeg';
import sudokuImg from '../../components/BannerPart3/img/v2/sudoku.jpeg';
import { allServices } from '../../components/Modal/TournamentInfoModal/allservicesData';

export const GAME_NAV_OPTIONS = [
  { key: 'wordly',      slug: 'wordly',        label: 'ওয়ার্ডলি পাজল' },
  { key: 'spellingBee', slug: 'spelling-bee',  label: 'স্পেলিং বি' },
  { key: 'memoryMatch', slug: 'memory-match',  label: 'মেমোরি ম্যাচ' },
  { key: 'sudoku',      slug: 'sudoku',        label: 'সুডোকু চ্যালেঞ্জ' },
];

export const SLUG_TO_KEY = {
  'wordly':        'wordly',
  'spelling-bee':  'spellingBee',
  'memory-match':  'memoryMatch',
  'sudoku':        'sudoku',
};

const sudokuSubscriptionMap = {
  SudokuEasy:   (pd) => pd?.isSubscribeSudokuEasy,
  SudokuMedium: (pd) => pd?.isSubscribeSudokuMedium,
  SudokuHard:   (pd) => pd?.isSubscribeSudokuHard,
  SudokuExpert: (pd) => pd?.isSubscribeSudokuExpert,
};

const sudokuEventIdMap = {
  SudokuEasy:   152,
  SudokuMedium: 153,
  SudokuHard:   154,
  SudokuExpert: 155,
};

export const gameConfig = {
  wordly: {
    label: 'ওয়ার্ডলি পাজল',
    bannerImg: wordlyImg,
    timeText: '১৮০ সেকেন্ড',
    roundsText: 'দৈনিক ২ রাউন্ড',
    defaultSubOption: 67,
    subOptionLabel: 'ভাষা সিলেক্ট করুন',
    // `lang` marks options whose label is entirely English, so a Bengali screen
    // reader voice switches instead of mispronouncing it (WCAG SC 3.1.2).
    subOptions: [
      { label: 'English', value: 67, lang: 'en' },
      { label: 'বাংলা',   value: 79 },
    ],
    getServiceType: () => 'Wordly',
    getIsSubscribed: (pd) => !!(pd?.isSubscribeWordly || pd?.isSubscribe),
    getEventId: (sub) => sub || 67,
    details: allServices.find(s => s.serviceType === 'Wordly')?.details,
  },

  spellingBee: {
    label: 'স্পেলিং বি',
    bannerImg: spellingBeeImg,
    timeText: '১৮০ সেকেন্ড',
    roundsText: 'দৈনিক ২ রাউন্ড',
    defaultSubOption: null,
    subOptionLabel: null,
    subOptions: null,
    getServiceType: () => 'SpellingBee',
    getIsSubscribed: (pd) => !!pd?.isSubscribeSpellingBee,
    getEventId: () => 134,
    details: allServices.find(s => s.serviceType === 'SpellingBee')?.details,
  },

  memoryMatch: {
    label: 'মেমোরি ম্যাচ',
    bannerImg: memoryMatchImg,
    timeText: 'আনলিমিটেড',
    roundsText: 'তিনটি লেভেল',
    defaultSubOption: 'beginner',
    subOptionLabel: 'ডিফিকাল্টি সিলেক্ট করুন',
    subOptions: [
      { label: 'Easy',   value: 'beginner',     lang: 'en' },
      { label: 'Medium', value: 'intermediate', lang: 'en' },
      { label: 'Hard',   value: 'advanced',     lang: 'en' },
    ],
    getServiceType: () => 'MemoryMatch',
    getIsSubscribed: (pd) => !!pd?.isSubscribeMemoryMatch,
    getEventId: () => 151,
    details: allServices.find(s => s.serviceType === 'MemoryMatch')?.details,
  },

  sudoku: {
    label: 'সুডোকু চ্যালেঞ্জ',
    bannerImg: sudokuImg,
    timeText: 'আনলিমিটেড',
    roundsText: 'চারটি লেভেল',
    defaultSubOption: 'SudokuEasy',
    subOptionLabel: 'লেভেল সিলেক্ট করুন',
    tierBased: true,
    subOptions: [
      { label: 'Starter',  value: 'SudokuEasy',   tierIndex: 1, emoji: '🟢', lang: 'en' },
      { label: 'Advanced', value: 'SudokuMedium',  tierIndex: 2, emoji: '🟡', lang: 'en' },
      { label: 'Champion', value: 'SudokuHard',    tierIndex: 3, emoji: '🟠', lang: 'en' },
      { label: 'Pro',      value: 'SudokuExpert',  tierIndex: 4, emoji: '🔴', lang: 'en' },
    ],
    getLockRequirements: (tierIndex, tp) => {
      if (tierIndex === 2) return {
        title: '🔒 Advanced Level এখনো আনলক হয়নি',
        conditionType: 'OR',
        requirements: [
          { label: '৬টি Easy Puzzle সম্পূর্ণ করুন', current: tp.easy_completions, total: 6 },
          { label: 'সপ্তাহে অন্তত ২ দিন Top 30 এ থাকুন', current: tp.easy_total_top_30, total: 2 },
        ],
        prevOption: 'SudokuEasy',
        prevLabel: 'Starter Level খেলুন',
      };
      if (tierIndex === 3) return {
        title: '🔒 Champion Level এখনো আনলক হয়নি',
        conditionType: 'AND',
        requirements: [
          { label: '৫টি Medium Puzzle সম্পূর্ণ করুন', current: tp.medium_completions, total: 5 },
          { label: 'সপ্তাহে অন্তত ২ দিন Top 30 এ থাকুন', current: tp.medium_total_top_30, total: 2 },
        ],
        prevOption: 'SudokuMedium',
        prevLabel: 'Advanced Level খেলুন',
      };
      if (tierIndex === 4) return {
        title: '🔒 Pro Level এখনো আনলক হয়নি',
        conditionType: 'AND',
        requirements: [
          { label: 'সপ্তাহে অন্তত ৪ দিন সক্রিয় থাকুন', current: tp.hard_max_active_days_in_week, total: 4 },
          { label: 'অন্তত একবার Top 20 এ থাকুন', current: tp.hard_total_top_20, total: 1 },
        ],
        prevOption: 'SudokuHard',
        prevLabel: 'Champion Level খেলুন',
      };
      return null;
    },
    getServiceType: (sub) => sub || 'SudokuEasy',
    getIsSubscribed: (pd, sub) => !!(sudokuSubscriptionMap[sub]?.(pd)),
    getEventId: (sub) => sudokuEventIdMap[sub] || 152,
    details: allServices.find(s => s.serviceType === 'allSudokuLevel')?.details,
  },
};
