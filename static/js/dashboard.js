async function deleteBuild(id) {
  if (!confirm('Remove this build record? This only removes the history entry.')) return;
  try {
    const res = await fetch(`/api/builds/${id}`, { method: 'DELETE' });
    if (res.ok) {
      const row = document.querySelector(`tr[data-id="${id}"]`);
      if (row) {
        row.style.transition = 'opacity 0.3s';
        row.style.opacity = '0';
        setTimeout(() => row.remove(), 300);
      }
    }
  } catch {
    alert('Failed to delete. Please try again.');
  }
}
