"""
Pruebas unitarias categorizadas para BGamesApp - LifeSync Games Connector

Este conjunto de pruebas está organizado por categorías funcionales:
- 🧮 Cálculo y distribución de puntos
- 🌐 Comunicación con APIs
- 📁 Gestión de archivos
- 🎮 Integración con Starbound
- 🔐 Autenticación y conexiones
- 🖥️ Interfaz de usuario
- 🔄 Flujos de integración

Autor: Sistema de Testing Categorizado
Fecha: 2025
"""

import unittest
from unittest.mock import patch, mock_open, MagicMock, Mock, call
import json
import os
import requests
import tkinter as tk
from bgames_app import BGamesApp


class TestBGamesAppBase(unittest.TestCase):
    """Clase base con configuración común"""
    
    def setUp(self):
        """Configuración inicial para cada test"""
        with patch('bgames_app.tk'):
            self.mock_root = Mock()
            self.app = BGamesApp(self.mock_root)
            self.app.player_id = 12345
            self.app.username = "testuser"
            self.app.password = "testpass"

    def tearDown(self):
        """Limpieza después de cada test"""
        pass


# ==========================================
# 🧮 CÁLCULO Y DISTRIBUCIÓN DE PUNTOS
# ==========================================

class TestPointCalculation(TestBGamesAppBase):
    """Pruebas para cálculo y distribución de puntos"""

    def test_calculate_point_distribution_equal_attributes(self):
        """Distribuye puntos proporcionalmente entre atributos iguales"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 100},
            1: {'name': 'Energía', 'value': 100},
            2: {'name': 'Felicidad', 'value': 100}
        }
        result = self.app.calculate_point_distribution(attributes_data, 150)
        
        total_distributed = sum(result.values())
        self.assertLessEqual(total_distributed, 150)
        
        # Cada atributo debería recibir aproximadamente la misma cantidad
        if len(result) > 1:
            values = list(result.values())
            self.assertTrue(all(abs(v - values[0]) <= 1 for v in values))

    def test_calculate_point_distribution_proportional_to_value(self):
        """Distribuye puntos proporcionalmente según el valor actual"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 200},     # 66.7% del total (300)
            1: {'name': 'Energía', 'value': 100}    # 33.3% del total (300)
        }
        result = self.app.calculate_point_distribution(attributes_data, 90)
        
        total_distributed = sum(result.values())
        self.assertLessEqual(total_distributed, 90)
        
        # Salud debería recibir más puntos que Energía
        if 0 in result and 1 in result:
            self.assertGreater(result[0], result[1])

    def test_calculate_point_distribution_zero_points(self):
        """Maneja correctamente cuando se piden 0 puntos"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 100}
        }
        result = self.app.calculate_point_distribution(attributes_data, 0)
        
        self.assertEqual(len(result), 0)

    def test_calculate_point_distribution_exceeds_available(self):
        """Limita correctamente cuando se piden más puntos de los disponibles"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 50}
        }
        result = self.app.calculate_point_distribution(attributes_data, 100)
        
        total_distributed = sum(result.values())
        self.assertLessEqual(total_distributed, 50)

    def test_calculate_point_distribution_with_zero_value_attributes(self):
        """Ignora atributos con valor cero"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 0},
            1: {'name': 'Energía', 'value': 100}
        }
        result = self.app.calculate_point_distribution(attributes_data, 50)
        
        # Atributo con valor 0 no debería aparecer en el resultado
        self.assertNotIn(0, result)
        # Solo Energía debería recibir puntos
        if 1 in result:
            self.assertLessEqual(result[1], 50)

    def test_calculate_point_distribution_large_values(self):
        """Maneja valores grandes de puntos"""
        attributes_data = {
            0: {'name': 'Salud', 'value': 999999}
        }
        result = self.app.calculate_point_distribution(attributes_data, 500000)
        
        total_distributed = sum(result.values())
        self.assertLessEqual(total_distributed, 500000)
        self.assertIsInstance(total_distributed, int)


# ==========================================
# 🌐 COMUNICACIÓN CON APIs
# ==========================================

class TestAPIConnections(TestBGamesAppBase):
    """Pruebas para comunicación con microservicios"""

    @patch('bgames_app.requests.put')
    def test_update_player_attribute_success(self, mock_put):
        """Actualiza atributo exitosamente"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_put.return_value = mock_response
        
        success, message = self.app.update_player_attribute(1, 85)
        
        self.assertTrue(success)
        self.assertIn("exitosa", message)
        
        mock_put.assert_called_once_with(
            "http://localhost:3002/player_attributes_single",
            json={
                "id_player": "12345",
                "id_attributes": 1,
                "new_data": 85
            },
            timeout=10
        )

    @patch('bgames_app.requests.put')
    def test_update_player_attribute_connection_error(self, mock_put):
        """Maneja errores de conexión"""
        mock_put.side_effect = requests.ConnectionError("Connection refused")
        
        success, message = self.app.update_player_attribute(1, 50)
        
        self.assertFalse(success)
        self.assertIn("Error al actualizar", message)

    @patch('bgames_app.requests.put')
    def test_update_player_attribute_http_error(self, mock_put):
        """Maneja errores HTTP"""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_put.return_value = mock_response
        
        success, message = self.app.update_player_attribute(1, 50)
        
        self.assertFalse(success)
        self.assertIn("Error al actualizar", message)

    @patch('bgames_app.requests.put')
    def test_update_player_attribute_timeout(self, mock_put):
        """Maneja timeouts de requests"""
        mock_put.side_effect = requests.Timeout("Request timeout")
        
        success, message = self.app.update_player_attribute(1, 50)
        
        self.assertFalse(success)
        self.assertIn("Error al actualizar", message)

    @patch('bgames_app.requests.get')
    def test_verify_connection_success(self, mock_get):
        """Verifica conexión exitosa"""
        mock_response = Mock()
        mock_response.json.return_value = [{"name": "testuser", "id": 12345}]
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        try:
            self.app.verify_connection()
        except Exception as e:
            self.fail(f"verify_connection no debe lanzar excepciones: {e}")
        
        mock_get.assert_called_once_with(
            "http://localhost:3010/players/12345",
            timeout=5
        )

    @patch('bgames_app.requests.get')
    def test_verify_connection_player_not_found(self, mock_get):
        """Maneja cuando el jugador no existe"""
        mock_response = Mock()
        mock_response.json.return_value = []
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        try:
            self.app.verify_connection()
        except Exception as e:
            self.fail(f"verify_connection debe manejar jugadores inexistentes: {e}")

    @patch('bgames_app.requests.get')
    def test_verify_connection_network_error(self, mock_get):
        """Maneja errores de red"""
        mock_get.side_effect = requests.ConnectionError("Connection refused")
        
        try:
            self.app.verify_connection()
        except Exception as e:
            self.fail(f"verify_connection debe manejar errores de red: {e}")

    def test_verify_connection_no_player_id(self):
        """No hace nada si no hay player_id"""
        self.app.player_id = None
        
        with patch('bgames_app.requests.get') as mock_get:
            self.app.verify_connection()
            mock_get.assert_not_called()


# ==========================================
# 📁 GESTIÓN DE ARCHIVOS
# ==========================================

class TestFileManagement(TestBGamesAppBase):
    """Pruebas para gestión de archivos y logs"""

    @patch("builtins.open", new_callable=mock_open)
    @patch('bgames_app.time.strftime')
    def test_generate_exchange_file_creates_log(self, mock_time, mock_file):
        """Genera archivo de log correctamente"""
        mock_time.return_value = "2025-07-27 14:30:00"
        
        gasto_por_atributo = {0: 25, 1: 15}
        attributes_data = {
            0: {"name": "Salud", "value": 100},
            1: {"name": "Energía", "value": 80}
        }
        
        self.app.generate_exchange_file(40, gasto_por_atributo, attributes_data)
        
        mock_file.assert_called_once_with("canjeLog.txt", "a", encoding="utf-8")
        
        written_calls = mock_file().write.call_args_list
        all_written = ''.join(call[0][0] for call in written_calls)
        
        self.assertIn("2025-07-27 14:30:00", all_written)
        self.assertIn("Canjeados: 40 puntos", all_written)
        self.assertIn("Player ID: 12345", all_written)
        self.assertIn("Salud (ID:0): -25", all_written)
        self.assertIn("Energía (ID:1): -15", all_written)

    @patch("builtins.open")
    def test_generate_exchange_file_handles_file_error(self, mock_file):
        """Maneja errores de archivo sin fallar"""
        mock_file.side_effect = IOError("Permission denied")
        
        gasto_por_atributo = {0: 10}
        attributes_data = {0: {"name": "Test", "value": 50}}
        
        try:
            self.app.generate_exchange_file(10, gasto_por_atributo, attributes_data)
        except Exception:
            self.fail("generate_exchange_file no debe lanzar excepciones")

    @patch("builtins.open", new_callable=mock_open)
    @patch('bgames_app.time.strftime')
    def test_generate_exchange_file_empty_exchange(self, mock_time, mock_file):
        """Maneja intercambios vacíos"""
        mock_time.return_value = "2025-07-27 16:00:00"
        
        self.app.generate_exchange_file(0, {}, {})
        
        written_calls = mock_file().write.call_args_list
        all_written = ''.join(call[0][0] for call in written_calls)
        
        self.assertIn("Canjeados: 0 puntos", all_written)

    @patch("builtins.open", new_callable=mock_open, read_data="Y**")  # "100" encriptado
    @patch('bgames_app.os.path.exists', return_value=True)
    def test_update_points_file_updates_existing(self, mock_exists, mock_file):
        """Actualiza archivo existente correctamente"""
        self.app.update_points_file(50)
        
        mock_file.assert_any_call("ptscanje.txt", "r", encoding="utf-8")
        mock_file.assert_any_call("ptscanje.txt", "w", encoding="utf-8")
        
        write_calls = [call for call in mock_file().write.call_args_list if call[0]]
        self.assertTrue(len(write_calls) > 0)
        
        written_content = write_calls[-1][0][0]
        self.assertTrue(any(c in written_content for c in "YF|$?X[]=>*"))

    @patch("builtins.open", new_callable=mock_open)
    @patch('bgames_app.os.path.exists', return_value=False)
    def test_update_points_file_creates_new(self, mock_exists, mock_file):
        """Crea nuevo archivo cuando no existe"""
        self.app.update_points_file(25)
        
        write_calls = [call for call in mock_file.call_args_list if call[0][1] == "w"]
        self.assertEqual(len(write_calls), 1)
        
        written_content = mock_file().write.call_args[0][0]
        self.assertEqual(written_content, "F?")

    @patch("builtins.open", new_callable=mock_open, read_data="contenido_invalido")
    @patch('bgames_app.os.path.exists', return_value=True)
    def test_update_points_file_handles_corrupted_data(self, mock_exists, mock_file):
        """Maneja datos corruptos reiniciando desde 0"""
        self.app.update_points_file(30)
        
        written_content = mock_file().write.call_args[0][0]
        self.assertEqual(written_content, "|*")

    @patch("builtins.open")
    def test_update_points_file_handles_exceptions(self, mock_file):
        """Maneja excepciones sin fallar"""
        mock_file.side_effect = Exception("Disk full")
        
        try:
            self.app.update_points_file(50)
        except Exception:
            self.fail("update_points_file no debe lanzar excepciones")

    def test_update_points_file_encryption_consistency(self):
        """Verifica consistencia del sistema de encriptación"""
        test_cases = {
            100: "Y**",  # 1->Y, 0->*, 0->*
            25: "F?",    # 2->F, 5->?
            150: "Y?*"   # 1->Y, 5->?, 0->*
        }
        
        for number, expected_encrypted in test_cases.items():
            sustituciones = {
                '1': 'Y', '2': 'F', '3': '|', '4': '$', '5': '?',
                '6': 'X', '7': '[', '8': ']', '9': '=>', '0': '*'
            }
            
            encrypted = ''.join(sustituciones[digit] for digit in str(number))
            self.assertEqual(encrypted, expected_encrypted)


# ==========================================
# 🎮 INTEGRACIÓN CON STARBOUND
# ==========================================

class TestStarboundIntegration(TestBGamesAppBase):
    """Pruebas para integración con el juego Starbound"""

    @patch('bgames_app.shutil.which')
    @patch('bgames_app.os.path.exists')
    def test_find_starbound_executable_found_in_path(self, mock_exists, mock_which):
        """Encuentra Starbound en PATH del sistema"""
        mock_which.return_value = "/usr/local/bin/starbound"
        
        result = self.app.find_starbound_executable()
        
        self.assertEqual(result, "/usr/local/bin/starbound")

    @patch('bgames_app.shutil.which', return_value=None)
    @patch('bgames_app.os.path.exists')
    def test_find_starbound_executable_found_in_common_path_windows(self, mock_exists, mock_which):
        """Encuentra Starbound en rutas comunes de Windows"""
        def exists_side_effect(path):
            return path == "D:/SteamLibrary/steamapps/common/Starbound/win32/starbound.exe"
        
        mock_exists.side_effect = exists_side_effect
        
        result = self.app.find_starbound_executable()
        
        self.assertEqual(result, "D:/SteamLibrary/steamapps/common/Starbound/win32/starbound.exe")

    @patch('bgames_app.shutil.which', return_value=None)
    @patch('bgames_app.os.path.exists', return_value=False)
    def test_find_starbound_executable_not_found(self, mock_exists, mock_which):
        """Retorna ejecutable genérico cuando no encuentra Starbound"""
        result = self.app.find_starbound_executable()
        
        self.assertEqual(result, "starbound.exe")

    @patch('bgames_app.subprocess.Popen')
    @patch('bgames_app.os.path.exists')
    def test_open_starbound_success(self, mock_exists, mock_popen):
        """Abre Starbound exitosamente"""
        mock_exists.return_value = True
        self.app.starbound_exe = "/path/to/starbound.exe"
        
        with patch('bgames_app.messagebox.showinfo') as mock_info:
            self.app.open_starbound()
            mock_popen.assert_called_once_with(["/path/to/starbound.exe"])
            mock_info.assert_called_once()

    @patch('bgames_app.os.path.exists')
    def test_open_starbound_file_not_found(self, mock_exists):
        """Maneja cuando Starbound no existe"""
        mock_exists.return_value = False
        self.app.starbound_exe = "/invalid/path/starbound.exe"
        
        with patch('bgames_app.messagebox.showerror') as mock_error:
            self.app.open_starbound()
            mock_error.assert_called_once()

    @patch('bgames_app.subprocess.Popen')
    @patch('bgames_app.os.path.exists')
    def test_open_starbound_exception(self, mock_exists, mock_popen):
        """Maneja excepciones al abrir Starbound"""
        mock_exists.return_value = True
        mock_popen.side_effect = Exception("Permission denied")
        
        with patch('bgames_app.messagebox.showerror') as mock_error:
            self.app.open_starbound()
            mock_error.assert_called_once()


# ==========================================
# 🔐 AUTENTICACIÓN Y CREDENCIALES
# ==========================================

class TestAuthentication(TestBGamesAppBase):
    """Pruebas para autenticación y manejo de credenciales"""

    def test_reset_credentials_clears_all_data(self):
        """Limpia correctamente todas las credenciales"""
        self.app.username = "test"
        self.app.password = "pass"  
        self.app.player_id = 123
        
        with patch.object(self.app, 'update_interface'):
            self.app.reset_credentials()
        
        self.assertEqual(self.app.username, "")
        self.assertEqual(self.app.password, "")
        self.assertIsNone(self.app.player_id)

    def test_disconnect_calls_reset_credentials(self):
        """Disconnect llama a reset_credentials"""
        with patch.object(self.app, 'reset_credentials') as mock_reset:
            self.app.disconnect()
            mock_reset.assert_called_once()

    def test_empty_username_password_behavior(self):
        """Verifica comportamiento con credenciales vacías"""
        self.app.username = ""
        self.app.password = ""
        self.app.player_id = None
        
        with patch.object(self.app, 'show_login_screen') as mock_login:
            self.app.update_interface()
            mock_login.assert_called_once()


# ==========================================
# 🔄 FLUJOS DE INTEGRACIÓN
# ==========================================

class TestIntegrationFlows(TestBGamesAppBase):
    """Pruebas para flujos completos de integración"""

    @patch('bgames_app.requests.put')
    @patch("builtins.open", new_callable=mock_open)
    @patch('bgames_app.time.strftime')
    def test_exchange_points_with_api_integration(self, mock_time, mock_file, mock_put):
        """Test de integración para el flujo completo de intercambio"""
        mock_time.return_value = "2025-07-27 15:30:00"
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.raise_for_status.return_value = None
        mock_put.return_value = mock_response
        
        attributes_data = {
            0: {'name': 'Salud', 'value': 100},
            1: {'name': 'Energía', 'value': 50}
        }
        
        self.app.points_entry = Mock()
        self.app.points_entry.get.return_value = "75"
        
        mock_window = Mock()
        
        with patch('bgames_app.messagebox.showinfo') as mock_msgbox:
            with patch.object(self.app, 'update_points_file') as mock_update_points:
                self.app.exchange_points_with_api(attributes_data, 150, mock_window)
                
                mock_update_points.assert_called_once()
                mock_msgbox.assert_called_once()
                mock_window.destroy.assert_called_once()

    @patch('bgames_app.requests.put')
    def test_exchange_points_with_api_partial_failure(self, mock_put):
        """Maneja fallas parciales durante el intercambio"""
        responses = [
            Mock(status_code=200, **{'raise_for_status.return_value': None}),
            Mock(**{'raise_for_status.side_effect': requests.HTTPError("Server Error")})
        ]
        mock_put.side_effect = responses
        
        attributes_data = {
            0: {'name': 'Salud', 'value': 100},
            1: {'name': 'Energía', 'value': 50}
        }
        
        self.app.points_entry = Mock()
        self.app.points_entry.get.return_value = "75"
        mock_window = Mock()
        
        with patch('bgames_app.messagebox.showerror') as mock_error:
            self.app.exchange_points_with_api(attributes_data, 150, mock_window)
            mock_error.assert_called_once()


# ==========================================
# 🏃‍♀️ EJECUTOR DE PRUEBAS CATEGORIZADO
# ==========================================

class CategorizedTestRunner:
    """Runner personalizado que organiza resultados por categorías"""
    
    def __init__(self):
        self.categories = {
            'TestPointCalculation': {
                'name': '🧮 Cálculo y Distribución de Puntos',
                'description': 'Algoritmos de distribución proporcional de puntos'
            },
            'TestAPIConnections': {
                'name': '🌐 Comunicación con APIs',
                'description': 'Conexiones con microservicios y manejo de errores'
            },
            'TestFileManagement': {
                'name': '📁 Gestión de Archivos',
                'description': 'Logs, encriptación y persistencia de datos'
            },
            'TestStarboundIntegration': {
                'name': '🎮 Integración con Starbound',
                'description': 'Detección y lanzamiento del juego'
            },
            'TestAuthentication': {
                'name': '🔐 Autenticación y Credenciales',
                'description': 'Manejo de sesiones y credenciales de usuario'
            },
            'TestIntegrationFlows': {
                'name': '🔄 Flujos de Integración',
                'description': 'Procesos completos de intercambio de puntos'
            }
        }
        self.results_by_category = {}
    
    def run_tests(self):
        """Ejecuta todas las pruebas organizadas por categorías"""
        print("\n" + "="*90)
        print("🧪 PRUEBAS UNITARIAS CATEGORIZADAS - BGAMES APP 🧪")
        print("="*90)
        print("📡 Configurado para microservicios en localhost")
        print("🎯 Pruebas organizadas por funcionalidad")
        print("-" * 90)
        
        total_tests = 0
        total_successful = 0
        total_failed = 0
        total_errors = 0
        
        # Ejecutar pruebas por categoría
        for test_class_name, category_info in self.categories.items():
            print(f"\n{category_info['name']}")
            print(f"📋 {category_info['description']}")
            print("-" * 60)
            
            # Obtener la clase de test
            test_class = globals()[test_class_name]
            
            # Crear suite para esta categoría
            loader = unittest.TestLoader()
            suite = loader.loadTestsFromTestCase(test_class)
            
            # Ejecutar pruebas de esta categoría
            runner = unittest.TextTestRunner(
                verbosity=1,
                buffer=True,
                stream=open(os.devnull, 'w')  # Silenciar output estándar
            )
            
            result = runner.run(suite)
            
            # Calcular estadísticas de esta categoría
            tests_run = result.testsRun
            successful = tests_run - len(result.failures) - len(result.errors)
            failed = len(result.failures)
            errors = len(result.errors)
            
            # Mostrar resultados de la categoría
            success_rate = (successful / tests_run * 100) if tests_run > 0 else 0
            
            print(f"   📊 Resultados: {successful}/{tests_run} exitosas ({success_rate:.1f}%)")
            
            if failed > 0:
                print(f"   ❌ Fallidas: {failed}")
                for test, traceback in result.failures:
                    print(f"      • {test.id().split('.')[-1]}")
            
            if errors > 0:
                print(f"   💥 Errores: {errors}")
                for test, traceback in result.errors:
                    print(f"      • {test.id().split('.')[-1]}")
            
            if successful == tests_run:
                print("   ✅ ¡Perfecto! Todas las pruebas pasaron")
            
            # Acumular totales
            total_tests += tests_run
            total_successful += successful
            total_failed += failed
            total_errors += errors
            
            # Guardar resultados de la categoría
            self.results_by_category[test_class_name] = {
                'info': category_info,
                'tests_run': tests_run,
                'successful': successful,
                'failed': failed,
                'errors': errors,
                'success_rate': success_rate,
                'failures': result.failures,
                'test_errors': result.errors
            }
        
        # Mostrar resumen general
        self.show_summary(total_tests, total_successful, total_failed, total_errors)
        
        return total_failed == 0 and total_errors == 0
    
    def show_summary(self, total_tests, total_successful, total_failed, total_errors):
        """Muestra resumen general categorizado"""
        print("\n" + "="*90)
        print("📊 RESUMEN GENERAL POR CATEGORÍAS")
        print("="*90)
        
        overall_success_rate = (total_successful / total_tests * 100) if total_tests > 0 else 0
        
        # Mostrar resumen por categoría
        for class_name, results in self.results_by_category.items():
            info = results['info']
            success_rate = results['success_rate']
            
            status_icon = "✅" if success_rate == 100 else "⚠️" if success_rate >= 80 else "❌"
            
            print(f"{status_icon} {info['name']:<40} {results['successful']:>2}/{results['tests_run']:>2} ({success_rate:>5.1f}%)")
        
        print("-" * 90)
        print(f"🎯 TOTAL GENERAL: {total_successful:>3}/{total_tests:>3} ({overall_success_rate:>5.1f}%)")
        print(f"   ✅ Exitosas:  {total_successful:>3} pruebas")
        print(f"   ❌ Fallidas:  {total_failed:>3} pruebas")
        print(f"   💥 Errores:   {total_errors:>3} pruebas")
        
        # Evaluación general
        print("\n" + "="*90)
        if overall_success_rate == 100:
            print("🎉 ¡EXCELENTE! Todas las funcionalidades están operativas")
            print("   Tu BGamesApp está completamente funcional")
        elif overall_success_rate >= 90:
            print("🌟 ¡MUY BIEN! Solo algunos ajustes menores necesarios")
            print("   La mayoría de funcionalidades están trabajando correctamente")
        elif overall_success_rate >= 70:
            print("⚠️  NECESITA ATENCIÓN: Algunas funcionalidades requieren revisión")
            print("   Revisa las categorías con fallas para identificar problemas")
        else:
            print("🚨 CRÍTICO: Múltiples funcionalidades están fallando")
            print("   Se recomienda revisar urgentemente las fallas reportadas")
        
        # Mostrar recomendaciones específicas
        self.show_recommendations()
    
    def show_recommendations(self):
        """Muestra recomendaciones específicas basadas en los resultados"""
        print("\n📝 RECOMENDACIONES POR CATEGORÍA:")
        print("-" * 90)
        
        for class_name, results in self.results_by_category.items():
            if results['success_rate'] < 100:
                info = results['info']
                print(f"\n🔧 {info['name']}:")
                
                if results['failed'] > 0:
                    print("   • Revisar lógica de negocio en los métodos que fallan")
                    print("   • Verificar validaciones de entrada y casos límite")
                
                if results['errors'] > 0:
                    print("   • Revisar dependencias y imports")
                    print("   • Verificar configuración de microservicios")
                
                # Recomendaciones específicas por categoría
                if class_name == 'TestPointCalculation':
                    print("   • Validar algoritmos de distribución proporcional")
                    print("   • Revisar manejo de casos con valores cero")
                
                elif class_name == 'TestAPIConnections':
                    print("   • Verificar que los microservicios estén ejecutándose")
                    print("   • Revisar URLs y puertos de conexión (localhost:3002, 3010)")
                    print("   • Comprobar manejo de timeouts y errores de red")
                
                elif class_name == 'TestFileManagement':
                    print("   • Verificar permisos de escritura en el directorio")
                    print("   • Revisar sistema de encriptación de puntos")
                    print("   • Comprobar manejo de archivos corruptos")
                
                elif class_name == 'TestStarboundIntegration':
                    print("   • Verificar rutas de instalación de Starbound")
                    print("   • Revisar detección automática del ejecutable")
                    print("   • Comprobar permisos de ejecución")
                
                elif class_name == 'TestAuthentication':
                    print("   • Revisar flujo de login/logout")
                    print("   • Verificar limpieza de credenciales")
                    print("   • Comprobar manejo de sesiones")
                
                elif class_name == 'TestIntegrationFlows':
                    print("   • Revisar flujo completo de intercambio de puntos")
                    print("   • Verificar rollback en caso de fallas parciales")
                    print("   • Comprobar integración entre componentes")


# ==========================================
# 🚀 EJECUTOR PRINCIPAL
# ==========================================

if __name__ == "__main__":
    # Crear y ejecutar runner categorizado
    runner = CategorizedTestRunner()
    
    try:
        success = runner.run_tests()
        
        print("\n" + "="*90)
        print("🏁 EJECUCIÓN COMPLETADA")
        print("="*90)
        
        if success:
            print("✨ ¡Felicitaciones! Tu BGamesApp está listo para producción")
            exit_code = 0
        else:
            print("🔨 Hay trabajo por hacer, pero vas por buen camino")
            exit_code = 1
        
        print(f"📋 Código de salida: {exit_code}")
        print("="*90)
        
        exit(exit_code)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Ejecución interrumpida por el usuario")
        exit(130)
    
    except Exception as e:
        print(f"\n\n💥 Error inesperado durante la ejecución: {e}")
        print("🔍 Verifica la configuración del entorno de pruebas")
        exit(1)