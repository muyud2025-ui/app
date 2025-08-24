import React, { createContext, useContext, useEffect, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as Localization from 'expo-localization';

interface I18nContextType {
  language: string;
  changeLanguage: (lang: string) => Promise<void>;
  t: (key: string) => string;
}

const I18nContext = createContext<I18nContextType | null>(null);

export const useI18n = () => {
  const context = useContext(I18nContext);
  if (!context) {
    throw new Error('useI18n must be used within an I18nProvider');
  }
  return context;
};

// Translations
const translations = {
  en: {
    // Auth
    login: 'Login',
    register: 'Register',
    email: 'Email',
    password: 'Password',
    username: 'Username',
    country: 'Country',
    language: 'Language',
    signIn: 'Sign In',
    signUp: 'Sign Up',
    dontHaveAccount: "Don't have an account?",
    alreadyHaveAccount: 'Already have an account?',
    
    // Main App
    home: 'Home',
    create: 'Create',
    profile: 'Profile',
    admin: 'Admin',
    logout: 'Logout',
    
    // Posts
    createPost: 'Create Post',
    videoPost: 'Video Post',
    audioPost: 'Audio Post',
    record: 'Record',
    stop: 'Stop',
    play: 'Play',
    post: 'Post',
    addText: 'Add text (max 3 words)',
    
    // Comments
    addComment: 'Add Comment',
    videoComment: 'Video Comment',
    audioComment: 'Audio Comment',
    addSymbols: 'Add symbols',
    
    // Common
    loading: 'Loading...',
    error: 'Error',
    success: 'Success',
    cancel: 'Cancel',
    save: 'Save',
    delete: 'Delete',
    edit: 'Edit',
  },
  ar: {
    // Auth
    login: 'تسجيل الدخول',
    register: 'إنشاء حساب',
    email: 'البريد الإلكتروني',
    password: 'كلمة المرور',
    username: 'اسم المستخدم',
    country: 'الدولة',
    language: 'اللغة',
    signIn: 'تسجيل الدخول',
    signUp: 'إنشاء حساب',
    dontHaveAccount: 'ليس لديك حساب؟',
    alreadyHaveAccount: 'لديك حساب بالفعل؟',
    
    // Main App
    home: 'الرئيسية',
    create: 'إنشاء',
    profile: 'الملف الشخصي',
    admin: 'الإدارة',
    logout: 'تسجيل الخروج',
    
    // Posts
    createPost: 'إنشاء منشور',
    videoPost: 'منشور فيديو',
    audioPost: 'منشور صوتي',
    record: 'تسجيل',
    stop: 'إيقاف',
    play: 'تشغيل',
    post: 'نشر',
    addText: 'إضافة نص (حد أقصى 3 كلمات)',
    
    // Comments
    addComment: 'إضافة تعليق',
    videoComment: 'تعليق فيديو',
    audioComment: 'تعليق صوتي',
    addSymbols: 'إضافة رموز',
    
    // Common
    loading: 'جاري التحميل...',
    error: 'خطأ',
    success: 'نجح',
    cancel: 'إلغاء',
    save: 'حفظ',
    delete: 'حذف',
    edit: 'تعديل',
  },
};

export const I18nProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [language, setLanguage] = useState('en');

  useEffect(() => {
    loadStoredLanguage();
  }, []);

  const loadStoredLanguage = async () => {
    try {
      const storedLanguage = await SecureStore.getItemAsync('user_language');
      if (storedLanguage) {
        setLanguage(storedLanguage);
      } else {
        // Use device locale as fallback
        const deviceLanguage = Localization.locale.split('-')[0];
        if (deviceLanguage === 'ar') {
          setLanguage('ar');
        }
      }
    } catch (error) {
      console.error('Error loading stored language:', error);
    }
  };

  const changeLanguage = async (lang: string) => {
    try {
      setLanguage(lang);
      await SecureStore.setItemAsync('user_language', lang);
    } catch (error) {
      console.error('Error saving language:', error);
    }
  };

  const t = (key: string): string => {
    return translations[language as keyof typeof translations]?.[key as keyof typeof translations.en] || key;
  };

  return (
    <I18nContext.Provider
      value={{
        language,
        changeLanguage,
        t,
      }}
    >
      {children}
    </I18nContext.Provider>
  );
};