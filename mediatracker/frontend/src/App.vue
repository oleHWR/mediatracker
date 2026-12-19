<template>
  <header>
    <h1>MediaTracker</h1>
  </header>
  <main>
    <RouterView :key="$route.path" />
  </main>
</template>
