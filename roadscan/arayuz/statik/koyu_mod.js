// Gradio'yu her zaman koyu modda açar (adrese ?__theme=dark ekler).
() => {
    const url = new URL(window.location);
    if (url.searchParams.get('__theme') !== 'dark') {
        url.searchParams.set('__theme', 'dark');
        window.location.href = url.href;
    }
}
