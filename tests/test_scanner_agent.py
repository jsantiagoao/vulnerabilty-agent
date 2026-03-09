"""Tests unitarios para SecurityScannerAgent"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from agents.scanner_agent import SecurityScannerAgent


class TestSecurityScannerAgent:
    
    @pytest.fixture
    def mock_page(self):
        page = Mock()
        page.goto = Mock()
        page.evaluate = Mock(return_value=False)
        page.wait_for_timeout = Mock()
        return page
    
    @pytest.fixture
    def mock_cookies(self):
        return [
            {'name': 'session', 'value': 'test123', 'domain': 'example.com'}
        ]
    
    @pytest.fixture
    def scanner(self, mock_page, mock_cookies):
        return SecurityScannerAgent(mock_page, mock_cookies)
    
    def test_scanner_initialization(self, scanner):
        """Test que el scanner se inicializa correctamente"""
        assert scanner.page is not None
        assert scanner.cookies is not None
        assert scanner.session is not None
        assert isinstance(scanner.results, list)
    
    @patch('agents.scanner_agent.requests.Session')
    def test_xss_detection_vulnerable(self, mock_session, scanner):
        """Test detección de XSS vulnerable"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '<script>alert("XSS")</script>'
        mock_response.elapsed.total_seconds.return_value = 0.5
        
        scanner.session.get = Mock(return_value=mock_response)
        
        test = {
            'type': 'XSS',
            'target': 'http://example.com',
            'field': 'q',
            'payload': '<script>alert("XSS")</script>'
        }
        
        result = scanner._test_xss(test)
        
        assert result['vulnerable'] == True
        assert result['xss_reflected'] == True
    
    @patch('agents.scanner_agent.requests.Session')
    def test_sql_injection_detection(self, mock_session, scanner):
        """Test detección de SQL Injection"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = 'MySQL syntax error near...'
        mock_response.elapsed.total_seconds.return_value = 0.3
        
        scanner.session.get = Mock(return_value=mock_response)
        
        test = {
            'type': 'SQL_INJECTION',
            'target': 'http://example.com',
            'field': 'id',
            'payload': "' OR '1'='1"
        }
        
        result = scanner._test_sql_injection(test)
        
        assert result['vulnerable'] == True
        assert result['error_based'] == True
    
    @patch('agents.scanner_agent.requests.Session')
    def test_security_headers_missing(self, mock_session, scanner):
        """Test detección de headers de seguridad faltantes"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.elapsed.total_seconds.return_value = 0.2
        
        scanner.session.get = Mock(return_value=mock_response)
        
        test = {
            'type': 'SECURITY_HEADERS',
            'target': 'http://example.com',
            'method': 'GET'
        }
        
        result = scanner._test_security_headers(test)
        
        assert result['vulnerable'] == True
        assert len(result['missing_headers']) > 0
    
    def test_execute_tests_with_multiple_cases(self, scanner):
        """Test ejecución de múltiples casos de prueba"""
        test_cases = [
            {'type': 'XSS', 'target': 'http://example.com', 'field': 'q', 'payload': '<script>'},
            {'type': 'CSRF', 'target': 'http://example.com', 'method': 'GET'}
        ]
        
        with patch.object(scanner, '_execute_single_test') as mock_execute:
            mock_execute.return_value = {'status': 'SAFE', 'vulnerable': False}
            
            results = scanner.execute_tests(test_cases)
            
            assert len(results) == 2
            assert mock_execute.call_count == 2
