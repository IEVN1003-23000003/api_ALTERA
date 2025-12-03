document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const correo = document.getElementById('correo').value;
  const contraseña = document.getElementById('contraseña').value;

  const response = await fetch('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ correo, contraseña }),
    credentials: 'include'
  });

  const data = await response.json();
  if (response.ok) {
    alert('Inicio de sesión exitoso');
    window.location.href = '/dashboard'; // Página que crearás después
  } else {
    alert(data.error || 'Error al iniciar sesión');
  }
});
