import unittest
from app import app, db, User, Note
import os

class TestStructionKata(unittest.TestCase):
    def setUp(self):
        """Configura el entorno de prueba antes de cada test."""
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Usa memoria para pruebas
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False  # Desactiva CSRF para pruebas
        self.app = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        """Limpia el entorno después de cada test."""
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_user(self):
        """Prueba el registro de un nuevo usuario."""
        response = self.app.post('/register', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Login', response.data)  # Verifica redirección a login
        user = User.query.filter_by(username='testuser').first()
        self.assertIsNotNone(user)

    def test_login_user(self):
        """Prueba el inicio de sesión de un usuario."""
        # Primero registramos un usuario
        self.app.post('/register', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        # Luego intentamos iniciar sesión
        response = self.app.post('/login', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Notas de testuser', response.data)  # Verifica redirección a notes

    def test_create_note(self):
        """Prueba la creación de una nota."""
        # Registramos e iniciamos sesión
        self.app.post('/register', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        response = self.app.post('/login', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        # Creamos una nota
        response = self.app.post('/notes', data={'content': 'Nota de prueba'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Nota de prueba', response.data)
        note = Note.query.filter_by(content='Nota de prueba').first()
        self.assertIsNotNone(note)

    def test_update_note(self):
        """Prueba la actualización de una nota."""
        # Registramos, iniciamos sesión y creamos una nota
        self.app.post('/register', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.app.post('/login', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.app.post('/notes', data={'content': 'Nota original'}, follow_redirects=True)
        note = Note.query.filter_by(content='Nota original').first()
        # Actualizamos la nota
        response = self.app.post('/notes', data={'edit_id': note.id, 'content': 'Nota actualizada'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Nota actualizada', response.data)
        updated_note = Note.query.get(note.id)
        self.assertEqual(updated_note.content, 'Nota actualizada')

    def test_delete_note(self):
        """Prueba la eliminación de una nota."""
        # Registramos, iniciamos sesión y creamos una nota
        self.app.post('/register', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.app.post('/login', data={'username': 'testuser', 'password': 'testpass'}, follow_redirects=True)
        self.app.post('/notes', data={'content': 'Nota a eliminar'}, follow_redirects=True)
        note = Note.query.filter_by(content='Nota a eliminar').first()
        # Eliminamos la nota
        response = self.app.post(f'/delete_note/{note.id}', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b'Nota a eliminar', response.data)
        deleted_note = Note.query.get(note.id)
        self.assertIsNone(deleted_note)

    def test_access_protected_route(self):
        """Prueba el acceso a una ruta protegida sin login."""
        response = self.app.get('/notes', follow_redirects=False)
        self.assertEqual(response.status_code, 302)  # Redirección a login
        self.assertIn(b'/login', response.location)

if __name__ == '__main__':
    unittest.main()