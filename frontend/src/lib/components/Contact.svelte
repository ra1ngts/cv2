<script>
  import { stateCtx, contactForm } from '../../store.svelte';
  import { isEmailValidate, markAsTouched, checkFields, showToast } from '../../utils';

  const ordering = ['name', 'email', 'subject', 'message'];

  markAsTouched();

  async function handleSend() {
    stateCtx.formErrors = {};
    if (stateCtx.isSubmitting) return;

    stateCtx.isSubmitting = true;

    ordering.forEach((key) => (stateCtx.touchedFields[key] = true));

    checkFields();

    if (!stateCtx.contactsData.name) {
      stateCtx.formErrors['name'] = stateCtx.translation?.contact?.errors?.name;
    }

    if (!isEmailValidate(stateCtx.contactsData.email)) {
      stateCtx.formErrors['email'] = stateCtx.translation?.contact?.errors?.email;
    }

    if (!stateCtx.contactsData.subject) {
      stateCtx.formErrors['subject'] = stateCtx.translation?.contact?.errors?.subject;
    }

    if (!stateCtx.contactsData.message) {
      stateCtx.formErrors['message'] = stateCtx.translation?.contact?.errors?.message;
    }

    if (Object.keys(stateCtx.formErrors).length > 0) {
      stateCtx.isSubmitting = false;
      return;
    }

    const isRu = document.documentElement.lang?.toLowerCase().startsWith('ru');

    try {
      let retry = 0;

      while (typeof window.grecaptcha === 'undefined' || !window.grecaptcha.execute) {
        await new Promise((r) => setTimeout(r, 100));
        if (retry++ > 50) {
          throw new Error(
            isRu
              ? 'Не удалось загрузить reCAPTCHA. Проверьте блокировщики рекламы.'
              : 'Failed to load reCAPTCHA. Check your ad blockers.',
          );
        }
      }

      const token = await new Promise((resolve, reject) => {
        window.grecaptcha.ready(() => {
          window.grecaptcha
            .execute(window.RECAPTCHA_SITE_KEY, { action: 'submit' })
            .then(resolve)
            .catch(() =>
              reject(
                new Error(
                  isRu ? 'Ошибка выполнения reCAPTCHA. Обновите страницу.' : 'reCAPTCHA execution error. Refresh page.',
                ),
              ),
            );
        });
      });

      if (!token) {
        throw new Error(isRu ? 'Не получен токен безопасности.' : 'Security token missing.');
      }

      const request = contactForm(token);

      const response = await fetch('', {
        method: 'POST',
        body: request,
        headers: {
          Accept: 'application/json',
          'X-CSRFToken': document.cookie.match(/csrftoken=([^;]+)/)?.[1] ?? '',
          'X-Requested-With': 'XMLHttpRequest',
        },
      });

      const contentType = response.headers.get('content-type') || '';
      const result = contentType.includes('application/json') ? await response.json() : null;

      if (!response.ok || result?.status === 'error') {
        if (result?.errors) {
          const cleanedErrors = {};
          for (const [field, array] of Object.entries(result.errors)) {
            cleanedErrors[field] = array[0]?.message;
          }
          stateCtx.formErrors = cleanedErrors;
        }

        let serverErrorMsg = result?.message;
        if (!serverErrorMsg) {
          if (response.status === 403) {
            serverErrorMsg = isRu
              ? 'Сессия устарела (CSRF). Обновите страницу.'
              : 'Session expired (CSRF). Please refresh the page.';
          } else if (response.status >= 500) {
            serverErrorMsg = isRu ? 'Ошибка сервера. Попробуйте позже.' : 'Server error. Please try again later.';
          } else {
            serverErrorMsg = isRu ? `Ошибка отправки (${response.status})` : `Submission error (${response.status})`;
          }
        }

        throw new Error(serverErrorMsg);
      }

      stateCtx.contactsData = { name: '', email: '', subject: '', message: '' };
      ordering.forEach((key) => (stateCtx.touchedFields[key] = false));
      showToast(result?.message || stateCtx.translation?.contact?.post?.success, 'success');
    } catch (error) {
      console.error('Submit Error:', error);
      const message =
        error.name === 'TypeError'
          ? isRu
            ? 'Нет соединения с сервером. Проверьте интернет.'
            : 'No connection to the server. Check your internet.'
          : error.message;

      showToast(message, 'error');
    } finally {
      stateCtx.isSubmitting = false;
    }
  }
</script>

<div class="max-w-md space-y-4">
  {#each ordering as orderItem}
    {#if stateCtx.form[orderItem]}
      {@const field = stateCtx.form[orderItem]}
      {@const showError = stateCtx.touchedFields[orderItem] && stateCtx.formErrors[orderItem]}

      <div class="flex flex-col">
        {#if field.input_type === 'textarea'}
          <textarea
            id={orderItem}
            name={orderItem}
            bind:value={stateCtx.contactsData[orderItem]}
            onblur={() => markAsTouched(orderItem)}
            oninput={() => stateCtx.touchedFields[orderItem] && checkFields()}
            rows="5"
            placeholder={showError ? stateCtx.formErrors[orderItem] : field.label}
            class="block w-full rounded-2xl border p-2.5 shadow-sm transition-all duration-300 outline-none {showError
              ? 'border-red-500 focus:border-red-500 focus:ring-red-200/20'
              : 'border-gray-500 focus:border-cyan-200 focus:ring-cyan-200/10'}"></textarea>
        {:else}
          <input
            type={field.input_type}
            id={orderItem}
            name={orderItem}
            bind:value={stateCtx.contactsData[orderItem]}
            onblur={() => markAsTouched(orderItem)}
            oninput={() => stateCtx.touchedFields[orderItem] && checkFields()}
            placeholder={showError ? stateCtx.formErrors[orderItem] : field.label}
            required={field.required}
            class="block w-full rounded-2xl border p-2.5 shadow-sm transition-all duration-300 outline-none {showError
              ? 'border-red-500 focus:border-red-500 focus:ring-red-200/20'
              : 'border-gray-500 focus:border-cyan-200 focus:ring-cyan-200/10'}"
          />
        {/if}
      </div>
    {/if}
  {/each}

  <button
    onclick={handleSend}
    disabled={stateCtx.isSubmitting}
    class="w-full rounded-2xl bg-cyan-400 px-4 py-3 font-bold text-cyan-800 shadow-lg shadow-cyan-400/30 transition-colors duration-300 hover:cursor-pointer hover:bg-cyan-200 disabled:cursor-not-allowed disabled:opacity-50 disabled:shadow-none disabled:hover:bg-cyan-400"
  >
    {stateCtx.isSubmitting ? stateCtx.translation?.contact?.post?.sending : stateCtx.translation?.contact?.post?.submit}
  </button>
</div>
