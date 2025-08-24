import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
} from 'react-native';
// Using simple TouchableOpacity for country/language selection for now
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useAuth } from '../../contexts/AuthContext';
import { useI18n } from '../../contexts/I18nContext';

const COUNTRIES = [
  { label: 'United States', value: 'US' },
  { label: 'United Kingdom', value: 'GB' },
  { label: 'Canada', value: 'CA' },
  { label: 'Saudi Arabia - المملكة العربية السعودية', value: 'SA' },
  { label: 'UAE - الإمارات العربية المتحدة', value: 'AE' },
  { label: 'Egypt - مصر', value: 'EG' },
  { label: 'Jordan - الأردن', value: 'JO' },
  { label: 'Lebanon - لبنان', value: 'LB' },
  { label: 'Palestine - فلسطين', value: 'PS' },
  { label: 'Iraq - العراق', value: 'IQ' },
  { label: 'Syria - سوريا', value: 'SY' },
  { label: 'Kuwait - الكويت', value: 'KW' },
  { label: 'Qatar - قطر', value: 'QA' },
  { label: 'Bahrain - البحرين', value: 'BH' },
  { label: 'Oman - عُمان', value: 'OM' },
  { label: 'Yemen - اليمن', value: 'YE' },
  { label: 'Morocco - المغرب', value: 'MA' },
  { label: 'Algeria - الجزائر', value: 'DZ' },
  { label: 'Tunisia - تونس', value: 'TN' },
  { label: 'Libya - ليبيا', value: 'LY' },
  { label: 'Sudan - السودان', value: 'SD' },
  { label: 'Germany', value: 'DE' },
  { label: 'France', value: 'FR' },
  { label: 'Spain', value: 'ES' },
  { label: 'Italy', value: 'IT' },
  { label: 'Netherlands', value: 'NL' },
  { label: 'Sweden', value: 'SE' },
  { label: 'Norway', value: 'NO' },
  { label: 'Denmark', value: 'DK' },
  { label: 'Australia', value: 'AU' },
  { label: 'New Zealand', value: 'NZ' },
  { label: 'Japan', value: 'JP' },
  { label: 'South Korea', value: 'KR' },
  { label: 'China', value: 'CN' },
  { label: 'India', value: 'IN' },
  { label: 'Brazil', value: 'BR' },
  { label: 'Mexico', value: 'MX' },
  { label: 'Argentina', value: 'AR' },
  { label: 'South Africa', value: 'ZA' },
  { label: 'Nigeria', value: 'NG' },
  { label: 'Kenya', value: 'KE' },
  { label: 'Ghana', value: 'GH' },
  { label: 'Ethiopia', value: 'ET' },
];

export default function Register() {
  const [email, setEmail] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [country, setCountry] = useState('US');
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  const [loading, setLoading] = useState(false);
  
  const { register } = useAuth();
  const { t, language, changeLanguage } = useI18n();
  const router = useRouter();

  const handleRegister = async () => {
    if (!email || !username || !password) {
      Alert.alert(t('error'), 'Please fill in all fields');
      return;
    }

    if (username.split(' ').length > 3) {
      Alert.alert(t('error'), 'Username cannot exceed 3 words');
      return;
    }

    setLoading(true);
    try {
      await register(email, username, password, country, selectedLanguage);
      router.replace('/(tabs)');
    } catch (error: any) {
      Alert.alert(t('error'), error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={styles.keyboardAvoid}
      >
        <ScrollView contentContainerStyle={styles.scrollContainer}>
          <View style={styles.header}>
            <Text style={styles.title}>Vtalk</Text>
            <Text style={styles.subtitle}>{t('register')}</Text>
            
            <View style={styles.languageSelector}>
              <TouchableOpacity
                style={[styles.langButton, language === 'en' && styles.activeLangButton]}
                onPress={() => changeLanguage('en')}
              >
                <Text style={[styles.langText, language === 'en' && styles.activeLangText]}>EN</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={[styles.langButton, language === 'ar' && styles.activeLangButton]}
                onPress={() => changeLanguage('ar')}
              >
                <Text style={[styles.langText, language === 'ar' && styles.activeLangText]}>العربية</Text>
              </TouchableOpacity>
            </View>
          </View>

          <View style={styles.form}>
            <TextInput
              style={styles.input}
              placeholder={t('email')}
              placeholderTextColor="#666"
              value={email}
              onChangeText={setEmail}
              keyboardType="email-address"
              autoCapitalize="none"
            />

            <TextInput
              style={styles.input}
              placeholder={t('username') + ' (max 3 words)'}
              placeholderTextColor="#666"
              value={username}
              onChangeText={setUsername}
            />

            <TextInput
              style={styles.input}
              placeholder={t('password')}
              placeholderTextColor="#666"
              value={password}
              onChangeText={setPassword}
              secureTextEntry
            />

            <TextInput
              style={styles.input}
              placeholder={t('country')}
              placeholderTextColor="#666"
              value={country}
              onChangeText={setCountry}
            />

            <View style={styles.languagePicker}>
              <Text style={styles.pickerLabel}>{t('language')}</Text>
              <View style={styles.languageOptions}>
                <TouchableOpacity
                  style={[
                    styles.languageOption,
                    selectedLanguage === 'en' && styles.activeLanguageOption
                  ]}
                  onPress={() => setSelectedLanguage('en')}
                >
                  <Text
                    style={[
                      styles.languageOptionText,
                      selectedLanguage === 'en' && styles.activeLanguageOptionText
                    ]}
                  >
                    English
                  </Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={[
                    styles.languageOption,
                    selectedLanguage === 'ar' && styles.activeLanguageOption
                  ]}
                  onPress={() => setSelectedLanguage('ar')}
                >
                  <Text
                    style={[
                      styles.languageOptionText,
                      selectedLanguage === 'ar' && styles.activeLanguageOptionText
                    ]}
                  >
                    العربية
                  </Text>
                </TouchableOpacity>
              </View>
            </View>

            <TouchableOpacity
              style={[styles.button, loading && styles.buttonDisabled]}
              onPress={handleRegister}
              disabled={loading}
            >
              <Text style={styles.buttonText}>
                {loading ? t('loading') : t('signUp')}
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.linkButton}
              onPress={() => router.push('/auth/login')}
            >
              <Text style={styles.linkText}>{t('alreadyHaveAccount')}</Text>
            </TouchableOpacity>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  keyboardAvoid: {
    flex: 1,
  },
  scrollContainer: {
    flexGrow: 1,
    justifyContent: 'center',
    paddingHorizontal: 32,
    paddingVertical: 24,
  },
  header: {
    alignItems: 'center',
    marginBottom: 32,
  },
  title: {
    fontSize: 48,
    fontWeight: 'bold',
    color: '#007AFF',
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 24,
    color: '#fff',
    marginBottom: 24,
  },
  languageSelector: {
    flexDirection: 'row',
    gap: 16,
  },
  langButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#333',
  },
  activeLangButton: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  langText: {
    color: '#666',
    fontSize: 14,
    fontWeight: '500',
  },
  activeLangText: {
    color: '#fff',
  },
  form: {
    gap: 16,
  },
  input: {
    backgroundColor: '#1a1a1a',
    borderRadius: 12,
    padding: 16,
    fontSize: 16,
    color: '#fff',
    borderWidth: 1,
    borderColor: '#333',
  },
  languagePicker: {
    gap: 8,
  },
  pickerLabel: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '500',
  },
  languageOptions: {
    flexDirection: 'row',
    gap: 12,
  },
  languageOption: {
    flex: 1,
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#333',
    backgroundColor: '#1a1a1a',
    alignItems: 'center',
  },
  activeLanguageOption: {
    backgroundColor: '#007AFF',
    borderColor: '#007AFF',
  },
  languageOptionText: {
    color: '#666',
    fontSize: 14,
    fontWeight: '500',
  },
  activeLanguageOptionText: {
    color: '#fff',
  },
  button: {
    backgroundColor: '#007AFF',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    marginTop: 8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  linkButton: {
    alignItems: 'center',
    marginTop: 16,
  },
  linkText: {
    color: '#007AFF',
    fontSize: 14,
  },
});