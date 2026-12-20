<script>
  import { onMount } from 'svelte';
  import { stateCtx } from '../../store.svelte';
  import Profile from './Profile.svelte';
  import Experience from './Experience.svelte';
  import Projects from './Projects.svelte';
  import Contact from './Contact.svelte';
  import Toast from './Toast.svelte';
  import Loader from './Loader.svelte';
  import { showToast } from '../../utils';

  const getCtx = async () => {
    stateCtx.loading = true;

    const isRu = document.documentElement.lang?.toLowerCase().startsWith('ru');

    try {
      const response = await fetch(window.location.pathname, {
        method: 'GET',
        headers: {
          Accept: 'application/json',
          'X-Requested-With': 'XMLHttpRequest',
        },
      });

      const contentType = response.headers.get('content-type') || '';
      const data = contentType.includes('application/json') ? await response.json() : null;

      if (!response.ok || data?.status !== 'success') {
        const errorMsg =
          data?.message ||
          (response.status >= 500
            ? isRu
              ? 'Ошибка на стороне сервера. Попробуйте обновить страницу.'
              : 'Server error. Please try refreshing the page.'
            : isRu
              ? `Ошибка загрузки данных (${response.status})`
              : `Failed to load data (${response.status})`);

        throw new Error(errorMsg);
      }

      stateCtx.profile = data.profile;
      stateCtx.categories = data.categories;
      stateCtx.certificates = data.certificates;
      stateCtx.backendSkills = data.backendSkills;
      stateCtx.frontendSkills = data.frontendSkills;
      stateCtx.tools = data.tools;
      stateCtx.experience = data.experience;
      stateCtx.projects = data.projects;
      stateCtx.form = data.form;
      stateCtx.translation = data.translation;
    } catch (error) {
      const message =
        error.name === 'TypeError'
          ? isRu
            ? 'Нет соединения с сервером. Проверьте интернет.'
            : 'No connection to the server. Check your internet.'
          : error.message;

      showToast(message, 'error');
    } finally {
      stateCtx.loading = false;
    }
  };

  const sections = $derived(
    stateCtx.translation?.app?.sectionTitle
      ? [
          { id: 'about', label: stateCtx.translation.app.sectionTitle.about },
          { id: 'experience', label: stateCtx.translation.app.sectionTitle.experience },
          { id: 'projects', label: stateCtx.translation.app.sectionTitle.projects },
          { id: 'contact', label: stateCtx.translation.app.sectionTitle.contact },
        ]
      : [],
  );

  onMount(() => {
    getCtx();
  });

  $effect(() => {
    if (sections.length === 0) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            stateCtx.activeSection = entry.target.id;
          }
        });
      },
      {
        rootMargin: '-20% 0px -60% 0px',
        threshold: 0,
      },
    );

    sections.forEach((section) => {
      const el = document.getElementById(section.id);
      if (el) observer.observe(el);
    });

    return () => observer.disconnect();
  });

  function scrollTo(id) {
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  }

  let flashlightElement = $state();

  function handleMouseMove(e) {
    if (!flashlightElement) return;
    const x = e.clientX;
    const y = e.clientY;
    flashlightElement.style.background = `radial-gradient(500px at ${x}px ${y}px, rgba(255, 255, 255, 0.15), transparent 80%)`;
  }
</script>

<svelte:window onmousemove={handleMouseMove} />

{#if stateCtx.loading}
  <Loader />
{:else}
  <div class="relative min-h-screen overflow-hidden bg-slate-950" id="flashlight-container">
    <div class="fixed top-0 z-100 w-full bg-linear-to-b from-gray-950/80 to-gray-800/40 backdrop-blur-md">
      <div class="container p-4">
        <nav class="flex items-center justify-between gap-2">
          {#each sections as section}
            <button
              onclick={() => scrollTo(section.id)}
              class="text-sm font-semibold transition-all duration-300 hover:text-cyan-200 md:text-xl {stateCtx.activeSection ===
              section.id
                ? 'text-cyan-400 [text-shadow:0_0_12px_rgba(34,211,238,0.85)]'
                : 'cursor-pointer text-gray-500'}"
            >
              {section.label}
            </button>
          {/each}
        </nav>
      </div>
    </div>

    <div class="relative z-10 container px-4 pt-16 sm:pt-20">
      <div
        bind:this={flashlightElement}
        id="flashlight"
        class="pointer-events-none fixed inset-0 z-30 transition-opacity duration-300"
        style="background: radial-gradient(600px at 50% 50%, rgba(255, 255, 255, 0.15), transparent 80%);"
      ></div>

      <section id="about" class="scroll-mt-16 pt-0 pb-6 sm:scroll-mt-20 sm:pb-10 lg:pb-16">
        <Profile />
      </section>

      <section id="experience" class="scroll-mt-10 py-6 sm:scroll-mt-10 sm:py-10 lg:scroll-mt-4 lg:py-16">
        <h2 class="pb-4 text-4xl">{stateCtx.translation?.app?.sectionTitle?.experience}</h2>
        <hr class="border-gray-500/50 py-2 opacity-50" />
        <Experience />
      </section>

      <section id="projects" class="scroll-mt-10 py-6 sm:scroll-mt-10 sm:py-10 lg:scroll-mt-4 lg:py-16">
        <h2 class="pb-4 text-4xl">{stateCtx.translation?.app?.sectionTitle?.projects}</h2>
        <hr class="border-gray-500/50 py-2 opacity-50" />
        <Projects />
      </section>

      <section
        id="contact"
        class="flex min-h-[calc(100dvh-2.5rem)] scroll-mt-10 flex-col justify-between pt-6 pb-2 sm:min-h-[calc(100dvh-2.5rem)] sm:scroll-mt-10 sm:pt-10 lg:min-h-[calc(100dvh-1rem)] lg:scroll-mt-4 lg:pt-16"
      >
        <div>
          <h2 class="pb-4 text-4xl">{stateCtx.translation?.app?.sectionTitle?.contact}</h2>
          <hr class="border-gray-500/50 py-2 opacity-50" />
          <Contact />
        </div>

        <div
          class="group mt-auto flex items-center justify-center gap-2 pt-6 pb-2 text-gray-800 transition-colors duration-300"
        >
          <a
            href="mailto:{stateCtx.profile?.email}"
            class="flex items-center justify-center gap-2 transition-colors duration-300 group-hover:text-cyan-200 sm:text-lg"
            aria-label="Mail to: {stateCtx.profile?.email}"
          >
            <svg
              class="h-8 w-8 fill-gray-800 transition-colors duration-300 group-hover:fill-cyan-200"
              viewBox="0 0 24 24"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <path
                d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2ZM12.24 15.25C13.02 15.25 13.79 14.96 14.38 14.44C14.69 14.17 15.17 14.2 15.44 14.51C15.71 14.82 15.68 15.3 15.37 15.57C14.5 16.34 13.39 16.76 12.24 16.76C9.62 16.76 7.49 14.63 7.49 12.01C7.49 9.39 9.62 7.26 12.24 7.26C13.39 7.26 14.51 7.68 15.37 8.45C15.68 8.72 15.71 9.2 15.44 9.51C15.16 9.82 14.69 9.85 14.38 9.58C13.79 9.06 13.03 8.77 12.24 8.77C10.45 8.77 8.99 10.23 8.99 12.02C8.99 13.81 10.45 15.25 12.24 15.25Z"
              />
            </svg>
            <div class="flex items-center justify-center">
              {new Date().getFullYear()}
              {stateCtx.translation?.app?.copyright}
            </div>
          </a>
        </div>
      </section>

      <Toast />
    </div>
  </div>
{/if}
