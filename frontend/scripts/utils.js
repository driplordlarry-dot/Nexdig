// Utility functions for DocHub

const Utils = {
    I18N: {
        en: {
            settings_title: 'Settings',
            settings_subtitle: 'Security, notifications, and app preferences.',
            settings_security: 'Security',
            settings_current_password: 'Current Password',
            settings_new_password: 'New Password',
            settings_change_password: 'Change Password',
            settings_notification_preferences: 'Notification Preferences',
            settings_email_updates: 'Email product updates',
            settings_workflow_alerts: 'Workflow alerts',
            settings_share_alerts: 'Share/access alerts',
            settings_save_preferences: 'Save Preferences',
            settings_appearance: 'Appearance & Localization',
            settings_language: 'Language',
            settings_theme: 'Theme',
            settings_theme_light: 'Light',
            settings_theme_dark: 'Dark',
            settings_theme_system: 'System',
            settings_save_app: 'Save App Settings',
            settings_session: 'Session',
            settings_session_desc: 'Sign out from this session safely.',
            settings_logout: 'Logout',
            settings_back_dashboard: 'Back to Dashboard',
            settings_saved_prefs: 'Notification preferences saved.',
            settings_saved_app: 'App settings saved.',
            settings_password_changed: 'Password changed successfully.',
            language_english: 'English',
            language_french: 'French',
            language_spanish: 'Spanish'
        },
        fr: {
            settings_title: 'Parametres',
            settings_subtitle: 'Securite, notifications et preferences de l application.',
            settings_security: 'Securite',
            settings_current_password: 'Mot de passe actuel',
            settings_new_password: 'Nouveau mot de passe',
            settings_change_password: 'Changer le mot de passe',
            settings_notification_preferences: 'Preferences de notification',
            settings_email_updates: 'Mises a jour produit par email',
            settings_workflow_alerts: 'Alertes de workflow',
            settings_share_alerts: 'Alertes de partage/acces',
            settings_save_preferences: 'Enregistrer les preferences',
            settings_appearance: 'Apparence et langue',
            settings_language: 'Langue',
            settings_theme: 'Theme',
            settings_theme_light: 'Clair',
            settings_theme_dark: 'Sombre',
            settings_theme_system: 'Systeme',
            settings_save_app: 'Enregistrer les parametres',
            settings_session: 'Session',
            settings_session_desc: 'Deconnectez-vous de cette session en toute securite.',
            settings_logout: 'Se deconnecter',
            settings_back_dashboard: 'Retour au tableau de bord',
            settings_saved_prefs: 'Preferences de notification enregistrees.',
            settings_saved_app: 'Parametres de l application enregistres.',
            settings_password_changed: 'Mot de passe modifie avec succes.',
            language_english: 'Anglais',
            language_french: 'Francais',
            language_spanish: 'Espagnol'
        },
        es: {
            settings_title: 'Configuracion',
            settings_subtitle: 'Seguridad, notificaciones y preferencias de la aplicacion.',
            settings_security: 'Seguridad',
            settings_current_password: 'Contrasena actual',
            settings_new_password: 'Nueva contrasena',
            settings_change_password: 'Cambiar contrasena',
            settings_notification_preferences: 'Preferencias de notificacion',
            settings_email_updates: 'Actualizaciones del producto por correo',
            settings_workflow_alerts: 'Alertas de flujo de trabajo',
            settings_share_alerts: 'Alertas de comparticion/acceso',
            settings_save_preferences: 'Guardar preferencias',
            settings_appearance: 'Apariencia e idioma',
            settings_language: 'Idioma',
            settings_theme: 'Tema',
            settings_theme_light: 'Claro',
            settings_theme_dark: 'Oscuro',
            settings_theme_system: 'Sistema',
            settings_save_app: 'Guardar configuracion',
            settings_session: 'Sesion',
            settings_session_desc: 'Cierra sesion de forma segura en este dispositivo.',
            settings_logout: 'Cerrar sesion',
            settings_back_dashboard: 'Volver al panel',
            settings_saved_prefs: 'Preferencias de notificacion guardadas.',
            settings_saved_app: 'Configuracion de la aplicacion guardada.',
            settings_password_changed: 'Contrasena cambiada correctamente.',
            language_english: 'Ingles',
            language_french: 'Frances',
            language_spanish: 'Espanol'
        }
    },

    UI_TEXT: {
        fr: {
            'Home': 'Accueil',
            'Features': 'Fonctionnalites',
            'Solutions': 'Solutions',
            'Pricing': 'Tarifs',
            'Contact': 'Contact',
            'Login': 'Connexion',
            'Get Started': 'Commencer',
            'Get Started Free': 'Commencer gratuitement',
            'Back to Home': 'Retour a l accueil',
            'Back to Dashboard': 'Retour au tableau de bord',
            'Dashboard': 'Tableau de bord',
            'Documents': 'Documents',
            'Workflows': 'Flux de travail',
            'Templates': 'Modeles',
            'Shared': 'Partages',
            'Categories': 'Categories',
            'Tags': 'Etiquettes',
            'Trash': 'Corbeille',
            'Profile': 'Profil',
            'Team': 'Equipe',
            'Settings': 'Parametres',
            'Logout': 'Se deconnecter',
            'Upload': 'Televerser',
            'Search documents, workflows, tags...': 'Rechercher des documents, flux et etiquettes...',
            'Welcome Back': 'Bon retour',
            'Sign In to Your Account': 'Connectez-vous a votre compte',
            'Email Address': 'Adresse e-mail',
            'Password': 'Mot de passe',
            'Remember me': 'Se souvenir de moi',
            'Forgot password?': 'Mot de passe oublie ?',
            'Sign In': 'Se connecter',
            'Or continue with': 'Ou continuer avec',
            'Google': 'Google',
            "Don't have an account?": 'Vous n avez pas de compte ?',
            'Sign up for free': 'Inscrivez-vous gratuitement',
            'Create Your Free Account': 'Creez votre compte gratuit',
            'Full Name': 'Nom complet',
            'Company Name (Optional)': 'Nom de l entreprise (optionnel)',
            'Confirm Password': 'Confirmer le mot de passe',
            'Create Free Account': 'Creer un compte gratuit',
            'Already have an account?': 'Vous avez deja un compte ?',
            'Sign in here': 'Connectez-vous ici',
            'Notification Preferences': 'Preferences de notification',
            'Appearance & Localization': 'Apparence et langue',
            'Language': 'Langue',
            'Theme': 'Theme',
            'Light': 'Clair',
            'Dark': 'Sombre',
            'System': 'Systeme',
            'Save App Settings': 'Enregistrer les parametres',
            'Session': 'Session',
            'Sign out from this session safely.': 'Deconnectez-vous de cette session en toute securite.',
            'Security, notifications, and app preferences.': 'Securite, notifications et preferences de l application.',
            'App Dashboard': 'Tableau de bord app',
            'Users': 'Utilisateurs',
            'Documents': 'Documents',
            'Activity Logs': 'Journaux d activite',
            'Filter by action/details/user': 'Filtrer par action/details/utilisateur',
            'Refresh': 'Actualiser',
            'Refreshing...': 'Actualisation...',
            'Time': 'Heure',
            'User': 'Utilisateur',
            'Action': 'Action',
            'Resource': 'Ressource',
            'Details': 'Details',
            'IP': 'IP',
            'No logs found': 'Aucun journal trouve',
            'Last refreshed: -': 'Derniere actualisation: -',
            'Last refreshed': 'Derniere actualisation',
            'About - DocHub': 'A propos - DocHub',
            'Admin Dashboard - DocHub': 'Tableau de bord admin - DocHub',
            'Admin Documents - DocHub': 'Documents admin - DocHub',
            'Admin Logs - DocHub': 'Journaux admin - DocHub',
            'Admin Users - DocHub': 'Utilisateurs admin - DocHub',
            'Blog - DocHub': 'Blog - DocHub',
            'Careers - DocHub': 'Carrieres - DocHub',
            'Categories - DocHub': 'Categories - DocHub',
            'Compliance - DocHub': 'Conformite - DocHub',
            'Contact Us - DocHub': 'Contactez-nous - DocHub',
            'Dashboard - DocHub': 'Tableau de bord - DocHub',
            'Demo - DocHub': 'Demo - DocHub',
            'Documents - DocHub': 'Documents - DocHub',
            'Features - DocHub': 'Fonctionnalites - DocHub',
            'Login - DocHub': 'Connexion - DocHub',
            'Pricing - DocHub': 'Tarifs - DocHub',
            'Privacy Policy - DocHub': 'Politique de confidentialite - DocHub',
            'Profile - DocHub': 'Profil - DocHub',
            'Sign Up - DocHub': 'Inscription - DocHub',
            'Security - DocHub': 'Securite - DocHub',
            'Settings - DocHub': 'Parametres - DocHub',
            'Shared - DocHub': 'Partage - DocHub',
            'Solutions - DocHub': 'Solutions - DocHub',
            'Tags - DocHub': 'Etiquettes - DocHub',
            'Team - DocHub': 'Equipe - DocHub',
            'Templates - DocHub': 'Modeles - DocHub',
            'Terms of Service - DocHub': 'Conditions d utilisation - DocHub',
            'Trash - DocHub': 'Corbeille - DocHub',
            'Workflows - DocHub': 'Flux de travail - DocHub',
            'DocHub - Document Management for Small Businesses': 'DocHub - Gestion documentaire pour petites entreprises'
        },
        es: {
            'Home': 'Inicio',
            'Features': 'Funciones',
            'Solutions': 'Soluciones',
            'Pricing': 'Precios',
            'Contact': 'Contacto',
            'Login': 'Iniciar sesion',
            'Get Started': 'Comenzar',
            'Get Started Free': 'Comenzar gratis',
            'Back to Home': 'Volver al inicio',
            'Back to Dashboard': 'Volver al panel',
            'Dashboard': 'Panel',
            'Documents': 'Documentos',
            'Workflows': 'Flujos de trabajo',
            'Templates': 'Plantillas',
            'Shared': 'Compartido',
            'Categories': 'Categorias',
            'Tags': 'Etiquetas',
            'Trash': 'Papelera',
            'Profile': 'Perfil',
            'Team': 'Equipo',
            'Settings': 'Configuracion',
            'Logout': 'Cerrar sesion',
            'Upload': 'Subir',
            'Search documents, workflows, tags...': 'Buscar documentos, flujos y etiquetas...',
            'Welcome Back': 'Bienvenido de nuevo',
            'Sign In to Your Account': 'Inicia sesion en tu cuenta',
            'Email Address': 'Correo electronico',
            'Password': 'Contrasena',
            'Remember me': 'Recordarme',
            'Forgot password?': 'Olvidaste tu contrasena?',
            'Sign In': 'Iniciar sesion',
            'Or continue with': 'O continuar con',
            'Google': 'Google',
            "Don't have an account?": 'No tienes una cuenta?',
            'Sign up for free': 'Registrate gratis',
            'Create Your Free Account': 'Crea tu cuenta gratis',
            'Full Name': 'Nombre completo',
            'Company Name (Optional)': 'Nombre de la empresa (opcional)',
            'Confirm Password': 'Confirmar contrasena',
            'Create Free Account': 'Crear cuenta gratis',
            'Already have an account?': 'Ya tienes una cuenta?',
            'Sign in here': 'Inicia sesion aqui',
            'Notification Preferences': 'Preferencias de notificacion',
            'Appearance & Localization': 'Apariencia e idioma',
            'Language': 'Idioma',
            'Theme': 'Tema',
            'Light': 'Claro',
            'Dark': 'Oscuro',
            'System': 'Sistema',
            'Save App Settings': 'Guardar configuracion',
            'Session': 'Sesion',
            'Sign out from this session safely.': 'Cierra sesion de forma segura en este dispositivo.',
            'Security, notifications, and app preferences.': 'Seguridad, notificaciones y preferencias de la aplicacion.',
            'App Dashboard': 'Panel de la app',
            'Users': 'Usuarios',
            'Documents': 'Documentos',
            'Activity Logs': 'Registros de actividad',
            'Filter by action/details/user': 'Filtrar por accion/detalles/usuario',
            'Refresh': 'Actualizar',
            'Refreshing...': 'Actualizando...',
            'Time': 'Hora',
            'User': 'Usuario',
            'Action': 'Accion',
            'Resource': 'Recurso',
            'Details': 'Detalles',
            'IP': 'IP',
            'No logs found': 'No se encontraron registros',
            'Last refreshed: -': 'Ultima actualizacion: -',
            'Last refreshed': 'Ultima actualizacion',
            'About - DocHub': 'Acerca de - DocHub',
            'Admin Dashboard - DocHub': 'Panel admin - DocHub',
            'Admin Documents - DocHub': 'Documentos admin - DocHub',
            'Admin Logs - DocHub': 'Registros admin - DocHub',
            'Admin Users - DocHub': 'Usuarios admin - DocHub',
            'Blog - DocHub': 'Blog - DocHub',
            'Careers - DocHub': 'Carreras - DocHub',
            'Categories - DocHub': 'Categorias - DocHub',
            'Compliance - DocHub': 'Cumplimiento - DocHub',
            'Contact Us - DocHub': 'Contactanos - DocHub',
            'Dashboard - DocHub': 'Panel - DocHub',
            'Demo - DocHub': 'Demo - DocHub',
            'Documents - DocHub': 'Documentos - DocHub',
            'Features - DocHub': 'Funciones - DocHub',
            'Login - DocHub': 'Iniciar sesion - DocHub',
            'Pricing - DocHub': 'Precios - DocHub',
            'Privacy Policy - DocHub': 'Politica de privacidad - DocHub',
            'Profile - DocHub': 'Perfil - DocHub',
            'Sign Up - DocHub': 'Registro - DocHub',
            'Security - DocHub': 'Seguridad - DocHub',
            'Settings - DocHub': 'Configuracion - DocHub',
            'Shared - DocHub': 'Compartido - DocHub',
            'Solutions - DocHub': 'Soluciones - DocHub',
            'Tags - DocHub': 'Etiquetas - DocHub',
            'Team - DocHub': 'Equipo - DocHub',
            'Templates - DocHub': 'Plantillas - DocHub',
            'Terms of Service - DocHub': 'Terminos del servicio - DocHub',
            'Trash - DocHub': 'Papelera - DocHub',
            'Workflows - DocHub': 'Flujos de trabajo - DocHub',
            'DocHub - Document Management for Small Businesses': 'DocHub - Gestion documental para pequenas empresas'
        }
    },
    WORD_TEXT: {
        fr: {
            Home: 'Accueil',
            Dashboard: 'Tableau de bord',
            Documents: 'Documents',
            Workflows: 'Flux',
            Templates: 'Modeles',
            Shared: 'Partages',
            Categories: 'Categories',
            Tags: 'Etiquettes',
            Trash: 'Corbeille',
            Profile: 'Profil',
            Team: 'Equipe',
            Settings: 'Parametres',
            Logout: 'Deconnexion',
            Login: 'Connexion',
            Register: 'Inscription',
            Search: 'Rechercher',
            Upload: 'Televerser',
            Refresh: 'Actualiser',
            Users: 'Utilisateurs',
            User: 'Utilisateur',
            Activity: 'Activite',
            Logs: 'Journaux',
            Time: 'Heure',
            Action: 'Action',
            Resource: 'Ressource',
            Details: 'Details',
            Language: 'Langue',
            Theme: 'Theme',
            Security: 'Securite',
            Notifications: 'Notifications',
            Save: 'Enregistrer',
            Back: 'Retour'
        },
        es: {
            Home: 'Inicio',
            Dashboard: 'Panel',
            Documents: 'Documentos',
            Workflows: 'Flujos',
            Templates: 'Plantillas',
            Shared: 'Compartido',
            Categories: 'Categorias',
            Tags: 'Etiquetas',
            Trash: 'Papelera',
            Profile: 'Perfil',
            Team: 'Equipo',
            Settings: 'Configuracion',
            Logout: 'Cerrar sesion',
            Login: 'Iniciar sesion',
            Register: 'Registro',
            Search: 'Buscar',
            Upload: 'Subir',
            Refresh: 'Actualizar',
            Users: 'Usuarios',
            User: 'Usuario',
            Activity: 'Actividad',
            Logs: 'Registros',
            Time: 'Hora',
            Action: 'Accion',
            Resource: 'Recurso',
            Details: 'Detalles',
            Language: 'Idioma',
            Theme: 'Tema',
            Security: 'Seguridad',
            Notifications: 'Notificaciones',
            Save: 'Guardar',
            Back: 'Volver'
        }
    },

    getLanguage() {
        const settings = JSON.parse(localStorage.getItem('dochub_settings') || '{}');
        return settings.app_lang || localStorage.getItem('lang') || 'en';
    },

    setLanguage(lang) {
        const valid = ['en', 'fr', 'es'].includes(lang) ? lang : 'en';
        const settings = JSON.parse(localStorage.getItem('dochub_settings') || '{}');
        settings.app_lang = valid;
        localStorage.setItem('dochub_settings', JSON.stringify(settings));
        localStorage.setItem('lang', valid);
        this.applyLanguage(valid);
        document.dispatchEvent(new CustomEvent('dochub:languagechange', { detail: { lang: valid } }));
        return valid;
    },

    getText(key, fallback = '') {
        const lang = this.getLanguage();
        const dict = this.I18N[lang] || this.I18N.en;
        return dict[key] || this.I18N.en[key] || fallback || key;
    },

    applyLanguage(lang = null, root = document) {
        const resolved = ['en', 'fr', 'es'].includes(lang) ? lang : this.getLanguage();
        document.documentElement.setAttribute('lang', resolved);
        const dict = this.I18N[resolved] || this.I18N.en;

        root.querySelectorAll('[data-i18n]').forEach((node) => {
            const key = node.getAttribute('data-i18n');
            const text = dict[key] || this.I18N.en[key];
            if (text) node.textContent = text;
        });

        root.querySelectorAll('[data-i18n-placeholder]').forEach((node) => {
            const key = node.getAttribute('data-i18n-placeholder');
            const text = dict[key] || this.I18N.en[key];
            if (text) node.setAttribute('placeholder', text);
        });

        this.translateDomText(root, resolved);

        return resolved;
    },

    translatePhrase(sourceText, lang) {
        if (!sourceText || lang === 'en') return sourceText;
        const map = this.UI_TEXT[lang] || {};
        if (map[sourceText]) return map[sourceText];

        const normalized = this.normalizeTranslationKey(sourceText);
        const normalizedMap = this.getNormalizedPhraseMap(lang);
        if (normalizedMap[normalized]) return normalizedMap[normalized];

        return this.translateWordsFallback(sourceText, lang);
    },

    normalizeTranslationKey(text) {
        return String(text || '')
            .replace(/\s+/g, ' ')
            .replace(/[.,!?;:()[\]{}]/g, '')
            .trim()
            .toLowerCase();
    },

    getNormalizedPhraseMap(lang) {
        if (!this._normalizedPhraseMaps) this._normalizedPhraseMaps = {};
        if (this._normalizedPhraseMaps[lang]) return this._normalizedPhraseMaps[lang];

        const map = this.UI_TEXT[lang] || {};
        const normalizedMap = {};
        Object.keys(map).forEach((key) => {
            normalizedMap[this.normalizeTranslationKey(key)] = map[key];
        });
        this._normalizedPhraseMaps[lang] = normalizedMap;
        return normalizedMap;
    },

    escapeRegExp(text) {
        return String(text).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    },

    translateWordsFallback(sourceText, lang) {
        const wordMap = this.WORD_TEXT[lang] || {};
        let out = sourceText;
        Object.keys(wordMap).forEach((word) => {
            const pattern = new RegExp(`\\b${this.escapeRegExp(word)}\\b`, 'gi');
            out = out.replace(pattern, (m) => {
                // Preserve uppercase style for fully uppercase tokens.
                if (m === m.toUpperCase()) return wordMap[word].toUpperCase();
                return wordMap[word];
            });
        });
        return out;
    },

    translateDomText(root = document, lang = null) {
        const resolved = ['en', 'fr', 'es'].includes(lang) ? lang : this.getLanguage();
        const elementRoot = root.body || root;

        const walker = document.createTreeWalker(elementRoot, NodeFilter.SHOW_TEXT, {
            acceptNode: (node) => {
                if (!node || !node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
                const parent = node.parentElement;
                if (!parent) return NodeFilter.FILTER_REJECT;
                if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEXTAREA'].includes(parent.tagName)) return NodeFilter.FILTER_REJECT;
                return NodeFilter.FILTER_ACCEPT;
            }
        });

        const textNodes = [];
        while (walker.nextNode()) {
            textNodes.push(walker.currentNode);
        }

        textNodes.forEach((node) => {
            if (!node.__i18nOriginal) {
                node.__i18nOriginal = node.nodeValue;
            }
            const original = node.__i18nOriginal;
            const trimmed = original.trim();
            if (!trimmed) return;

            const translatedTrimmed = this.translatePhrase(trimmed, resolved);
            const leading = original.match(/^\s*/)?.[0] || '';
            const trailing = original.match(/\s*$/)?.[0] || '';
            node.nodeValue = `${leading}${translatedTrimmed}${trailing}`;
        });

        elementRoot.querySelectorAll('[placeholder]').forEach((el) => {
            if (!el.dataset.i18nOriginalPlaceholder) {
                el.dataset.i18nOriginalPlaceholder = el.getAttribute('placeholder') || '';
            }
            const original = el.dataset.i18nOriginalPlaceholder;
            if (!original) return;
            el.setAttribute('placeholder', this.translatePhrase(original, resolved));
        });

        elementRoot.querySelectorAll('input[type="button"], input[type="submit"]').forEach((el) => {
            if (!el.dataset.i18nOriginalValue) {
                el.dataset.i18nOriginalValue = el.value || '';
            }
            const original = el.dataset.i18nOriginalValue;
            if (!original) return;
            el.value = this.translatePhrase(original, resolved);
        });

        elementRoot.querySelectorAll('[title]').forEach((el) => {
            if (!el.dataset.i18nOriginalTitle) {
                el.dataset.i18nOriginalTitle = el.getAttribute('title') || '';
            }
            const original = el.dataset.i18nOriginalTitle;
            if (!original) return;
            el.setAttribute('title', this.translatePhrase(original, resolved));
        });

        elementRoot.querySelectorAll('[aria-label]').forEach((el) => {
            if (!el.dataset.i18nOriginalAriaLabel) {
                el.dataset.i18nOriginalAriaLabel = el.getAttribute('aria-label') || '';
            }
            const original = el.dataset.i18nOriginalAriaLabel;
            if (!original) return;
            el.setAttribute('aria-label', this.translatePhrase(original, resolved));
        });

        if (document && document.title) {
            if (!this._originalTitle) this._originalTitle = document.title;
            const baseTitle = this._originalTitle;
            document.title = this.translatePhrase(baseTitle, resolved);
        }
    },

    observeLanguageMutations() {
        if (this._langObserverStarted) return;
        this._langObserverStarted = true;

        const observer = new MutationObserver((mutations) => {
            if (this.getLanguage() === 'en') return;
            for (const mutation of mutations) {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        this.translateDomText(node, this.getLanguage());
                    } else if (node.nodeType === Node.TEXT_NODE && node.parentElement) {
                        this.translateDomText(node.parentElement, this.getLanguage());
                    }
                });
                if (mutation.type === 'characterData' && mutation.target && mutation.target.parentElement) {
                    this.translateDomText(mutation.target.parentElement, this.getLanguage());
                }
            }
        });
        observer.observe(document.body, { childList: true, characterData: true, subtree: true });
    },

    // Format file size
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },
    
    // Format date
    formatDate(dateString, options = {}) {
        const date = new Date(dateString);
        const defaultOptions = {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        };
        const localeByLang = { en: 'en-US', fr: 'fr-FR', es: 'es-ES' };
        const locale = localeByLang[this.getLanguage()] || 'en-US';
        return date.toLocaleDateString(locale, { ...defaultOptions, ...options });
    },
    
    // Get file icon based on file type
    getFileIcon(fileType) {
        const iconMap = {
            'pdf': 'file-pdf',
            'doc': 'file-word',
            'docx': 'file-word',
            'xls': 'file-excel',
            'xlsx': 'file-excel',
            'ppt': 'file-powerpoint',
            'pptx': 'file-powerpoint',
            'txt': 'file-alt',
            'jpg': 'file-image',
            'jpeg': 'file-image',
            'png': 'file-image',
            'gif': 'file-image',
            'zip': 'file-archive',
            'rar': 'file-archive',
            'mp3': 'file-audio',
            'mp4': 'file-video'
        };
        return iconMap[fileType?.toLowerCase()] || 'file';
    },
    
    // Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // Throttle function
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    },
    
    // Copy to clipboard
    copyToClipboard(text) {
        return new Promise((resolve, reject) => {
            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(text)
                    .then(resolve)
                    .catch(reject);
            } else {
                // Fallback for older browsers
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.left = '-999999px';
                textArea.style.top = '-999999px';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                try {
                    document.execCommand('copy');
                    resolve();
                } catch (err) {
                    reject(err);
                }
                document.body.removeChild(textArea);
            }
        });
    },
    
    // Generate unique ID
    generateId() {
        return 'id-' + Math.random().toString(36).substr(2, 9);
    },
    
    // Validate email
    validateEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },
    
    // Validate URL
    validateUrl(url) {
        try {
            new URL(url);
            return true;
        } catch (_) {
            return false;
        }
    },

    // Theme helpers
    getPreferredTheme() {
        const settings = JSON.parse(localStorage.getItem('dochub_settings') || '{}');
        const choice = settings.app_theme || localStorage.getItem('theme') || 'light';
        if (choice === 'system') {
            return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
        }
        return choice === 'dark' ? 'dark' : 'light';
    },

    applyTheme(themeChoice) {
        const resolved = themeChoice === 'system'
            ? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
            : (themeChoice === 'dark' ? 'dark' : 'light');
        document.documentElement.setAttribute('data-theme', resolved);
        return resolved;
    },

    initTheme() {
        const settings = JSON.parse(localStorage.getItem('dochub_settings') || '{}');
        const choice = settings.app_theme || localStorage.getItem('theme') || 'light';
        this.applyTheme(choice);
    },
    
    // Sanitize HTML
    sanitizeHtml(html) {
        const temp = document.createElement('div');
        temp.textContent = html;
        return temp.innerHTML;
    },
    
    // Get query parameters
    getQueryParams() {
        const params = {};
        const queryString = window.location.search.slice(1);
        const pairs = queryString.split('&');
        
        pairs.forEach(pair => {
            const [key, value] = pair.split('=');
            if (key) {
                params[decodeURIComponent(key)] = decodeURIComponent(value || '');
            }
        });
        
        return params;
    },
    
    // Set query parameter
    setQueryParam(key, value) {
        const params = new URLSearchParams(window.location.search);
        params.set(key, value);
        const newUrl = `${window.location.pathname}?${params.toString()}`;
        window.history.replaceState({}, '', newUrl);
    },
    
    // Remove query parameter
    removeQueryParam(key) {
        const params = new URLSearchParams(window.location.search);
        params.delete(key);
        const newUrl = `${window.location.pathname}${params.toString() ? '?' + params.toString() : ''}`;
        window.history.replaceState({}, '', newUrl);
    },
    
    // Show notification
    showNotification(message, type = 'info', duration = 5000) {
        // Remove existing notifications
        const existingNotifications = document.querySelectorAll('.notification');
        existingNotifications.forEach(n => n.remove());
        
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-${type === 'success' ? 'check-circle' : 
                                 type === 'error' ? 'exclamation-circle' : 
                                 type === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
                <span>${this.sanitizeHtml(message)}</span>
            </div>
            <button class="notification-close">
                <i class="fas fa-times"></i>
            </button>
        `;
        
        // Add styles if not already added
        if (!document.querySelector('#notification-styles')) {
            const style = document.createElement('style');
            style.id = 'notification-styles';
            style.textContent = `
                .notification {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    background: white;
                    padding: 1rem 1.5rem;
                    border-radius: 8px;
                    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    z-index: 9999;
                    animation: slideIn 0.3s ease;
                    max-width: 400px;
                }
                .notification-success {
                    border-left: 4px solid #4CAF50;
                }
                .notification-error {
                    border-left: 4px solid #f44336;
                }
                .notification-warning {
                    border-left: 4px solid #ff9800;
                }
                .notification-info {
                    border-left: 4px solid #2196F3;
                }
                .notification-content {
                    flex: 1;
                    display: flex;
                    align-items: center;
                    gap: 10px;
                }
                .notification-content i {
                    font-size: 1.2rem;
                }
                .notification-success .notification-content i {
                    color: #4CAF50;
                }
                .notification-error .notification-content i {
                    color: #f44336;
                }
                .notification-warning .notification-content i {
                    color: #ff9800;
                }
                .notification-info .notification-content i {
                    color: #2196F3;
                }
                .notification-close {
                    background: none;
                    border: none;
                    color: #666;
                    cursor: pointer;
                    padding: 4px;
                    font-size: 0.9rem;
                }
                @keyframes slideIn {
                    from {
                        transform: translateX(100%);
                        opacity: 0;
                    }
                    to {
                        transform: translateX(0);
                        opacity: 1;
                    }
                }
            `;
            document.head.appendChild(style);
        }
        
        document.body.appendChild(notification);
        
        // Close button
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => {
            notification.remove();
        });
        
        // Auto-remove after duration
        if (duration > 0) {
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.remove();
                }
            }, duration);
        }
        
        return notification;
    },
    
    // Show confirmation dialog
    showConfirmation(message, title = 'Confirm') {
        return new Promise((resolve) => {
            // Create modal
            const modal = document.createElement('div');
            modal.className = 'modal';
            modal.innerHTML = `
                <div class="modal-content">
                    <div class="modal-header">
                        <h3>${this.sanitizeHtml(title)}</h3>
                    </div>
                    <div class="modal-body">
                        <p>${this.sanitizeHtml(message)}</p>
                    </div>
                    <div class="modal-footer">
                        <button class="btn btn-secondary" id="confirmCancel">Cancel</button>
                        <button class="btn btn-primary" id="confirmOk">OK</button>
                    </div>
                </div>
            `;
            
            document.body.appendChild(modal);
            modal.style.display = 'block';
            
            // Add styles if not already added
            if (!document.querySelector('#modal-styles')) {
                const style = document.createElement('style');
                style.id = 'modal-styles';
                style.textContent = `
                    .modal {
                        display: none;
                        position: fixed;
                        top: 0;
                        left: 0;
                        width: 100%;
                        height: 100%;
                        background: rgba(0,0,0,0.5);
                        z-index: 1000;
                        align-items: center;
                        justify-content: center;
                    }
                    .modal-content {
                        background: white;
                        border-radius: 8px;
                        width: 90%;
                        max-width: 500px;
                        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
                    }
                    .modal-header {
                        padding: 1.5rem;
                        border-bottom: 1px solid #eee;
                    }
                    .modal-body {
                        padding: 1.5rem;
                    }
                    .modal-footer {
                        padding: 1rem 1.5rem;
                        border-top: 1px solid #eee;
                        display: flex;
                        justify-content: flex-end;
                        gap: 1rem;
                    }
                `;
                document.head.appendChild(style);
            }
            
            // Button handlers
            const cancelBtn = modal.querySelector('#confirmCancel');
            const okBtn = modal.querySelector('#confirmOk');
            
            const cleanup = () => {
                modal.remove();
            };
            
            cancelBtn.addEventListener('click', () => {
                cleanup();
                resolve(false);
            });
            
            okBtn.addEventListener('click', () => {
                cleanup();
                resolve(true);
            });
            
            // Close on background click
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    cleanup();
                    resolve(false);
                }
            });
        });
    },
    
    // Load JSON file
    async loadJson(url) {
        try {
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Error loading JSON:', error);
            throw error;
        }
    },
    
    // Save JSON file
    async saveJson(url, data) {
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('Error saving JSON:', error);
            throw error;
        }
    },
    
    // Get current time in ISO format
    getCurrentISOTime() {
        return new Date().toISOString();
    },
    
    // Calculate time difference
    timeDifference(from, to = new Date()) {
        const diff = new Date(to) - new Date(from);
        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);
        
        if (days > 0) return `${days} day${days !== 1 ? 's' : ''} ago`;
        if (hours > 0) return `${hours} hour${hours !== 1 ? 's' : ''} ago`;
        if (minutes > 0) return `${minutes} minute${minutes !== 1 ? 's' : ''} ago`;
        return `${seconds} second${seconds !== 1 ? 's' : ''} ago`;
    },
    
    // Truncate text
    truncateText(text, maxLength = 100) {
        if (text.length <= maxLength) return text;
        return text.substring(0, maxLength) + '...';
    },
    
    // Generate random color
    generateRandomColor() {
        const letters = '0123456789ABCDEF';
        let color = '#';
        for (let i = 0; i < 6; i++) {
            color += letters[Math.floor(Math.random() * 16)];
        }
        return color;
    },
    
    // Generate pastel color
    generatePastelColor() {
        const hue = Math.floor(Math.random() * 360);
        return `hsl(${hue}, 70%, 85%)`;
    },
    
    // Detect mobile device
    isMobile() {
        return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
    },
    
    // Detect touch device
    isTouchDevice() {
        return 'ontouchstart' in window || navigator.maxTouchPoints > 0;
    },
    
    // Get browser info
    getBrowserInfo() {
        const ua = navigator.userAgent;
        let browser = 'Unknown';
        let version = '';
        
        if (ua.indexOf('Chrome') > -1) {
            browser = 'Chrome';
            version = ua.match(/Chrome\/([0-9.]+)/)?.[1] || '';
        } else if (ua.indexOf('Firefox') > -1) {
            browser = 'Firefox';
            version = ua.match(/Firefox\/([0-9.]+)/)?.[1] || '';
        } else if (ua.indexOf('Safari') > -1) {
            browser = 'Safari';
            version = ua.match(/Version\/([0-9.]+)/)?.[1] || '';
        } else if (ua.indexOf('Edge') > -1) {
            browser = 'Edge';
            version = ua.match(/Edge\/([0-9.]+)/)?.[1] || '';
        } else if (ua.indexOf('MSIE') > -1 || ua.indexOf('Trident/') > -1) {
            browser = 'IE';
            version = ua.match(/(MSIE |rv:)([0-9.]+)/)?.[2] || '';
        }
        
        return { browser, version };
    },
    
    // Check if online
    isOnline() {
        return navigator.onLine;
    },
    
    // Get device pixel ratio
    getPixelRatio() {
        return window.devicePixelRatio || 1;
    },
    
    // Scroll to element
    scrollToElement(elementId, offset = 0) {
        const element = document.getElementById(elementId);
        if (element) {
            const elementPosition = element.getBoundingClientRect().top;
            const offsetPosition = elementPosition + window.pageYOffset - offset;
            
            window.scrollTo({
                top: offsetPosition,
                behavior: 'smooth'
            });
        }
    },
    
    // Scroll to top
    scrollToTop() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    },
    
    // Toggle element visibility
    toggleVisibility(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            element.classList.toggle('hidden');
        }
    },
    
    // Add loading spinner
    addLoadingSpinner(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = `
                <div class="loading-spinner">
                    <div class="spinner"></div>
                    <p>Loading...</p>
                </div>
            `;
        }
    },
    
    // Remove loading spinner
    removeLoadingSpinner(containerId) {
        const container = document.getElementById(containerId);
        if (container) {
            const spinner = container.querySelector('.loading-spinner');
            if (spinner) {
                spinner.remove();
            }
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    if (window.Utils && typeof Utils.initTheme === 'function') {
        Utils.initTheme();
    }
    if (window.Utils && typeof Utils.applyLanguage === 'function') {
        Utils.applyLanguage();
    }
    if (window.Utils && typeof Utils.observeLanguageMutations === 'function') {
        Utils.observeLanguageMutations();
    }
    // Re-apply language after late script rendering on content-heavy pages.
    if (window.Utils && typeof Utils.applyLanguage === 'function') {
        setTimeout(() => Utils.applyLanguage(), 300);
        setTimeout(() => Utils.applyLanguage(), 1200);
    }
});

// Initialize utilities when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Add any initialization code here
    
    // Example: Add fade-in animation to elements with data-animate attribute
    const animateElements = document.querySelectorAll('[data-animate]');
    animateElements.forEach((element, index) => {
        element.style.animationDelay = `${index * 0.1}s`;
        element.classList.add('animate-in');
    });
    
    // Add CSS for animations if not already added
    if (!document.querySelector('#animation-styles')) {
        const style = document.createElement('style');
        style.id = 'animation-styles';
        style.textContent = `
            .animate-in {
                animation: fadeIn 0.5s ease forwards;
                opacity: 0;
            }
            @keyframes fadeIn {
                to {
                    opacity: 1;
                }
            }
            .loading-spinner {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                padding: 2rem;
            }
            .loading-spinner .spinner {
                width: 40px;
                height: 40px;
                border: 3px solid #f3f3f3;
                border-top: 3px solid #3498db;
                border-radius: 50%;
                animation: spin 1s linear infinite;
                margin-bottom: 1rem;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
    }
});

// Make Utils available globally
window.Utils = Utils;
