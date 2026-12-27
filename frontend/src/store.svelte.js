// stateCtx
export const stateCtx = $state({
  loading: true,
  profile: {},
  categories: [],
  certificates: [],
  frontendSkills: [],
  backendSkills: [],
  tools: [],
  experience: [],
  projects: [],
  form: {},
  translation: {},
  contactsData: {
    name: '',
    subject: '',
    message: '',
    email: '',
  },
  isSubmitting: false,
  formErrors: {},
  touchedFields: {},
  toast: {
    show: false,
    message: '',
    type: 'success',
  },
  activeSection: 'about',
});

export const contactForm = (captcha = null) => {
  const form = new FormData();
  form.set('name', stateCtx.contactsData.name || '');
  form.set('subject', stateCtx.contactsData.subject || '');
  form.set('message', stateCtx.contactsData.message || '');
  form.set('email', stateCtx.contactsData.email || '');

  if (captcha) {
    form.set('captcha', captcha);
  }

  return form;
};
