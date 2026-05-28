<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <div class="brand-mark">
          <span>AI</span>
          <i />
        </div>
        <div>
          <strong>Agentic RAG 智能体</strong>
          <span>Customer Service Workspace</span>
        </div>
      </div>
      <nav class="nav" aria-label="Main navigation">
        <RouterLink to="/">智能客服</RouterLink>
        <RouterLink to="/retrieve">检索调试</RouterLink>
        <RouterLink to="/batch">批量处理</RouterLink>
      </nav>
    </header>
    <main class="main-view">
      <RouterView />
    </main>
  </div>
</template>
