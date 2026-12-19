import { stateCtx } from './store.svelte';

// formateDate
export function formateDate(date) {
  if (!date) return '...';

  const dateObj = new Date(date);

  if (isNaN(dateObj.getTime())) {
    console.error(`Error date formatting: ${date}`);
    return 'Date not found';
  }

  const isRu = document.documentElement.lang?.toLowerCase().startsWith('ru');

  if (isRu) {
    return dateObj.toLocaleDateString('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    });
  }

  return dateObj
    .toLocaleDateString('en-US', {
      month: '2-digit',
      year: 'numeric',
    })
    .replace('/', ' / ');
}

// getDuration
export function getDuration(startDate, endDate, isCurrent) {
  const start = formateDate(startDate);

  if (isCurrent || !endDate) {
    return `${start} — ${stateCtx.translation?.utils?.present ?? ''}`;
  }

  const end = formateDate(endDate);
  return `${start} — ${end}`;
}

// Email address validation
export function isEmailValidate(email) {
  const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
  // console.log('isEmailValidate:', pattern.test(email));
  return pattern.test(email);
}

// Check touched field
export function markAsTouched(field) {
  if (field) {
    stateCtx.touchedFields[field] = true;
  }

  checkFields();
}

// checkFields
export function checkFields() {
  if (!stateCtx.contactsData.name?.trim()) {
    stateCtx.formErrors['name'] = stateCtx.translation?.contact?.errors?.name;
  } else {
    delete stateCtx.formErrors['name'];
  }

  if (!isEmailValidate(stateCtx.contactsData.email?.trim() || '')) {
    stateCtx.formErrors['email'] = stateCtx.translation?.contact?.errors?.email;
  } else {
    delete stateCtx.formErrors['email'];
  }

  if (!stateCtx.contactsData.subject?.trim()) {
    stateCtx.formErrors['subject'] = stateCtx.translation?.contact?.errors?.subject;
  } else {
    delete stateCtx.formErrors['subject'];
  }

  if (!stateCtx.contactsData.message?.trim()) {
    stateCtx.formErrors['message'] = stateCtx.translation?.contact?.errors?.message;
  } else {
    delete stateCtx.formErrors['message'];
  }
}

let toastTimer;

// showToast
export function showToast(message, type = 'success') {
  clearTimeout(toastTimer);
  stateCtx.toast.message = message;
  stateCtx.toast.type = type;
  stateCtx.toast.show = true;

  toastTimer = setTimeout(() => {
    if (stateCtx.toast) {
      stateCtx.toast.show = false;
    }
  }, 3000);
}
