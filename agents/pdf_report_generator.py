"""Generador de reportes PDF profesionales"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
from typing import Dict, List
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from utils.helpers import setup_logger

logger = setup_logger(__name__)

class PDFReportGenerator:
    def __init__(self, output_folder: str):
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Configurar estilos personalizados"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#764ba2'),
            spaceAfter=8,
            fontName='Helvetica-Bold'
        ))
        
    def generate_pdf_report(self, analysis_data: Dict, target_url: str, metrics: Dict) -> str:
        """Genera reporte PDF completo"""
        logger.info("Generando reporte PDF")
        
        pdf_path = self.output_folder / 'security_report.pdf'
        doc = SimpleDocTemplate(str(pdf_path), pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
        
        story = []
        
        # 1. Portada
        story.extend(self._create_cover_page(target_url, metrics))
        story.append(PageBreak())
        
        # 2. Índice
        story.extend(self._create_index())
        story.append(PageBreak())
        
        # 3. Resumen Ejecutivo y Score Cards
        story.extend(self._create_executive_summary(analysis_data, metrics))
        story.append(PageBreak())
        
        # 4. Métricas de Ejecución
        story.extend(self._create_execution_metrics(metrics, target_url))
        story.append(PageBreak())
        
        # 5. Análisis de Seguridad
        story.extend(self._create_security_analysis(analysis_data))
        story.append(PageBreak())
        
        # 6. Recomendaciones Priorizadas
        story.extend(self._create_recommendations(analysis_data))
        story.append(PageBreak())
        
        # 7. Conclusiones
        story.extend(self._create_conclusions(analysis_data))
        
        doc.build(story)
        logger.info(f"Reporte PDF generado: {pdf_path}")
        return str(pdf_path)
    
    def _create_cover_page(self, target_url: str, metrics: Dict) -> List:
        """Crea portada del reporte"""
        elements = []
        
        elements.append(Spacer(1, 2*inch))
        elements.append(Paragraph("🛡️ AUDITORÍA DE SEGURIDAD", self.styles['CustomTitle']))
        elements.append(Paragraph("AI Pentest Agent", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.5*inch))
        
        elements.append(Paragraph(f"<b>Sistema Objetivo:</b> {target_url}", self.styles['Normal']))
        elements.append(Paragraph(f"<b>Fecha:</b> {metrics.get('execution_date', 'N/A')}", self.styles['Normal']))
        elements.append(Spacer(1, 2*inch))
        
        elements.append(Paragraph("© 2024 2bcore - Security Team", self.styles['Normal']))
        
        return elements
    
    def _create_index(self) -> List:
        """Crea índice de contenidos"""
        elements = []
        
        elements.append(Paragraph("ÍNDICE DE CONTENIDOS", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.3*inch))
        
        index_items = [
            "1. Resumen Ejecutivo y Score Cards",
            "2. Métricas de Ejecución",
            "3. Análisis de Seguridad",
            "   3.1 OWASP Top 10",
            "   3.2 Pruebas de Seguridad Adicionales",
            "4. Recomendaciones Priorizadas",
            "   4.1 Urgentes",
            "   4.2 Planeación",
            "   4.3 Futuras Implementaciones",
            "5. Conclusiones y Decisión de Despliegue"
        ]
        
        for item in index_items:
            elements.append(Paragraph(item, self.styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))
        
        return elements
    
    def _create_executive_summary(self, analysis_data: Dict, metrics: Dict) -> List:
        """Crea resumen ejecutivo con score cards"""
        elements = []
        
        elements.append(Paragraph("1. RESUMEN EJECUTIVO Y SCORE CARDS", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Score Cards de Ejecución
        exec_data = [
            ['Métrica', 'Valor'],
            ['Casos de Prueba Ejecutados', str(metrics.get('total_tests', 0))],
            ['Vulnerabilidades Críticas', str(analysis_data.get('critical_count', 0))],
            ['Vulnerabilidades Altas', str(analysis_data.get('high_count', 0))],
            ['Vulnerabilidades Medias', str(analysis_data.get('medium_count', 0))],
            ['Vulnerabilidades Bajas', str(analysis_data.get('low_count', 0))],
            ['Tiempo de Ejecución', metrics.get('execution_time', 'N/A')]
        ]
        
        exec_table = Table(exec_data, colWidths=[3*inch, 2*inch])
        exec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(exec_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Score Cards de Funcionamiento
        elements.append(Paragraph("Score de Funcionamiento", self.styles['SubSection']))
        func_score = self._calculate_functionality_score(analysis_data)
        elements.append(Paragraph(f"<b>Calificación: {func_score}/10</b>", self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Gráfica de funcionamiento
        func_chart = self._create_functionality_chart(analysis_data)
        if func_chart:
            elements.append(func_chart)
        elements.append(Spacer(1, 0.3*inch))
        
        # Score Cards de Seguridad
        elements.append(Paragraph("Score de Seguridad", self.styles['SubSection']))
        sec_score = analysis_data.get('security_score', 0) / 10
        elements.append(Paragraph(f"<b>Calificación: {sec_score:.1f}/10</b>", self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Gráfica de seguridad
        sec_chart = self._create_security_chart(analysis_data)
        if sec_chart:
            elements.append(sec_chart)
        elements.append(Spacer(1, 0.3*inch))
        
        # Score de UX
        elements.append(Paragraph("Score de UX", self.styles['SubSection']))
        ux_score = self._calculate_ux_score(analysis_data)
        elements.append(Paragraph(f"<b>Calificación: {ux_score}/10</b>", self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Gráfica de UX
        ux_chart = self._create_ux_chart(analysis_data)
        if ux_chart:
            elements.append(ux_chart)
        
        return elements
    
    def _create_execution_metrics(self, metrics: Dict, target_url: str) -> List:
        """Crea sección de métricas de ejecución"""
        elements = []
        
        elements.append(Paragraph("2. MÉTRICAS DE EJECUCIÓN", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        metrics_data = [
            ['Métrica', 'Valor'],
            ['Fecha de Ejecución', metrics.get('execution_date', 'N/A')],
            ['Hora de Inicio', metrics.get('start_time', 'N/A')],
            ['Hora de Fin', metrics.get('end_time', 'N/A')],
            ['Tiempo Total', metrics.get('execution_time', 'N/A')],
            ['Módulos Probados', str(metrics.get('modules_tested', 0))],
            ['Capturas de Pantalla', str(metrics.get('screenshots', 0))],
            ['URL del Sistema', target_url]
        ]
        
        metrics_table = Table(metrics_data, colWidths=[2.5*inch, 3.5*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(metrics_table)
        
        return elements
    
    def _create_security_analysis(self, analysis_data: Dict) -> List:
        """Crea análisis de seguridad"""
        elements = []
        
        elements.append(Paragraph("3. ANÁLISIS DE SEGURIDAD", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        # 3.1 OWASP Top 10
        elements.append(Paragraph("3.1 OWASP Top 10", self.styles['SubSection']))
        owasp_vulns = [v for v in analysis_data.get('vulnerabilities', []) 
                       if 'OWASP' in v.get('category', '')]
        
        if owasp_vulns:
            for vuln in owasp_vulns[:10]:
                elements.append(Paragraph(
                    f"<b>{vuln['type']}</b> - {vuln['severity']}", 
                    self.styles['Normal']
                ))
                elements.append(Paragraph(f"Endpoint: {vuln['endpoint']}", self.styles['Normal']))
                elements.append(Paragraph(f"{vuln['description']}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("✅ No se encontraron vulnerabilidades OWASP Top 10", self.styles['Normal']))
        
        elements.append(Spacer(1, 0.2*inch))
        
        # 3.2 Pruebas Adicionales
        elements.append(Paragraph("3.2 Pruebas de Seguridad Adicionales", self.styles['SubSection']))
        other_vulns = [v for v in analysis_data.get('vulnerabilities', []) 
                       if 'OWASP' not in v.get('category', '')]
        
        if other_vulns:
            for vuln in other_vulns[:10]:
                elements.append(Paragraph(
                    f"<b>{vuln['type']}</b> - {vuln['severity']}", 
                    self.styles['Normal']
                ))
                elements.append(Paragraph(f"{vuln['description']}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("✅ No se encontraron vulnerabilidades adicionales", self.styles['Normal']))
        
        return elements
    
    def _create_recommendations(self, analysis_data: Dict) -> List:
        """Crea recomendaciones priorizadas"""
        elements = []
        
        elements.append(Paragraph("4. RECOMENDACIONES PRIORIZADAS", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        recommendations = analysis_data.get('recommendations', [])
        
        # 4.1 Urgentes
        elements.append(Paragraph("4.1 Urgentes (Críticas y Altas)", self.styles['SubSection']))
        urgent = [r for r in recommendations if r.get('severity') in ['CRITICAL', 'HIGH']]
        if urgent:
            for rec in urgent:
                elements.append(Paragraph(
                    f"• <b>{rec['type']}</b> ({rec['count']} ocurrencias)", 
                    self.styles['Normal']
                ))
                elements.append(Paragraph(f"  {rec['recommendation']}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("✅ No hay recomendaciones urgentes", self.styles['Normal']))
        
        elements.append(Spacer(1, 0.2*inch))
        
        # 4.2 Planeación
        elements.append(Paragraph("4.2 Planeación (Medias)", self.styles['SubSection']))
        planning = [r for r in recommendations if r.get('severity') == 'MEDIUM']
        if planning:
            for rec in planning[:5]:
                elements.append(Paragraph(
                    f"• <b>{rec['type']}</b> ({rec['count']} ocurrencias)", 
                    self.styles['Normal']
                ))
                elements.append(Paragraph(f"  {rec['recommendation']}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("✅ No hay recomendaciones de planeación", self.styles['Normal']))
        
        elements.append(Spacer(1, 0.2*inch))
        
        # 4.3 Futuras Implementaciones
        elements.append(Paragraph("4.3 Futuras Implementaciones (Bajas)", self.styles['SubSection']))
        future = [r for r in recommendations if r.get('severity') == 'LOW']
        if future:
            for rec in future[:5]:
                elements.append(Paragraph(
                    f"• <b>{rec['type']}</b> ({rec['count']} ocurrencias)", 
                    self.styles['Normal']
                ))
                elements.append(Paragraph(f"  {rec['recommendation']}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
        else:
            elements.append(Paragraph("✅ No hay recomendaciones futuras", self.styles['Normal']))
        
        return elements
    
    def _create_conclusions(self, analysis_data: Dict) -> List:
        """Crea conclusiones y decisión de despliegue"""
        elements = []
        
        elements.append(Paragraph("5. CONCLUSIONES Y DECISIÓN DE DESPLIEGUE", self.styles['SectionTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Tabla resumen
        elements.append(Paragraph("Resumen de Hallazgos", self.styles['SubSection']))
        
        summary_data = [
            ['Severidad', 'Cantidad'],
            ['Críticas', str(analysis_data.get('critical_count', 0))],
            ['Altas', str(analysis_data.get('high_count', 0))],
            ['Medias', str(analysis_data.get('medium_count', 0))],
            ['Bajas', str(analysis_data.get('low_count', 0))],
            ['Total', str(analysis_data.get('total_vulnerabilities', 0))]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Decisión de despliegue
        elements.append(Paragraph("Decisión de Despliegue a Producción", self.styles['SubSection']))
        
        decision = analysis_data.get('deployment_decision', {})
        recommendation = decision.get('recommendation', 'REVISAR')
        reason = decision.get('reason', 'Análisis pendiente')
        
        elements.append(Paragraph(f"<b>Decisión: {recommendation}</b>", self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        elements.append(Paragraph(f"<b>Justificación:</b>", self.styles['Normal']))
        elements.append(Paragraph(reason, self.styles['Normal']))
        
        return elements
    
    def _calculate_functionality_score(self, analysis_data: Dict) -> float:
        """Calcula score de funcionamiento"""
        base_score = 10.0
        critical = analysis_data.get('critical_count', 0)
        high = analysis_data.get('high_count', 0)
        
        # Penalizar por vulnerabilidades que afectan funcionamiento
        base_score -= (critical * 1.5)
        base_score -= (high * 0.5)
        
        return max(0, min(10, base_score))
    
    def _calculate_ux_score(self, analysis_data: Dict) -> float:
        """Calcula score de UX"""
        base_score = 8.5
        
        # Penalizar por problemas de UX
        vulns = analysis_data.get('vulnerabilities', [])
        ux_issues = [v for v in vulns if 'XSS' in v.get('type', '') or 'CLICKJACKING' in v.get('type', '')]
        
        base_score -= len(ux_issues) * 0.3
        
        return max(0, min(10, base_score))
    
    def _create_functionality_chart(self, analysis_data: Dict) -> Image:
        """Crea gráfica de funcionamiento"""
        try:
            fig, ax = plt.subplots(figsize=(6, 4))
            
            categories = ['Estabilidad', 'Navegación', 'Consistencia\nde Datos']
            values = [
                max(0, 10 - analysis_data.get('critical_count', 0) * 2),
                max(0, 10 - analysis_data.get('high_count', 0) * 1),
                max(0, 10 - analysis_data.get('medium_count', 0) * 0.5)
            ]
            
            ax.bar(categories, values, color=['#667eea', '#764ba2', '#f093fb'])
            ax.set_ylim(0, 10)
            ax.set_ylabel('Calificación')
            ax.set_title('Score de Funcionamiento')
            
            chart_path = self.output_folder / 'func_chart.png'
            plt.savefig(chart_path, bbox_inches='tight')
            plt.close()
            
            return Image(str(chart_path), width=4*inch, height=2.5*inch)
        except Exception as e:
            logger.error(f"Error creando gráfica de funcionamiento: {e}")
            return None
    
    def _create_security_chart(self, analysis_data: Dict) -> Image:
        """Crea gráfica de seguridad"""
        try:
            fig, ax = plt.subplots(figsize=(6, 4))
            
            categories = ['Headers\nSeguridad', 'Protección\nXSS', 'Control\nAcceso', 'Almacenamiento\nSeguro']
            
            vulns = analysis_data.get('vulnerabilities', [])
            header_issues = len([v for v in vulns if 'HEADER' in v.get('type', '')])
            xss_issues = len([v for v in vulns if 'XSS' in v.get('type', '')])
            access_issues = len([v for v in vulns if 'IDOR' in v.get('type', '') or 'ACCESS' in v.get('type', '')])
            storage_issues = len([v for v in vulns if 'STORAGE' in v.get('type', '') or 'TOKEN' in v.get('type', '')])
            
            values = [
                max(0, 10 - header_issues * 2),
                max(0, 10 - xss_issues * 3),
                max(0, 10 - access_issues * 2.5),
                max(0, 10 - storage_issues * 2)
            ]
            
            ax.bar(categories, values, color=['#667eea', '#764ba2', '#f093fb', '#4facfe'])
            ax.set_ylim(0, 10)
            ax.set_ylabel('Calificación')
            ax.set_title('Score de Seguridad')
            
            chart_path = self.output_folder / 'sec_chart.png'
            plt.savefig(chart_path, bbox_inches='tight')
            plt.close()
            
            return Image(str(chart_path), width=4*inch, height=2.5*inch)
        except Exception as e:
            logger.error(f"Error creando gráfica de seguridad: {e}")
            return None
    
    def _create_ux_chart(self, analysis_data: Dict) -> Image:
        """Crea gráfica de UX"""
        try:
            fig, ax = plt.subplots(figsize=(6, 4))
            
            categories = ['Usabilidad', 'Claridad\nMensajes', 'Diseño\nVisual']
            values = [8.5, 8.0, 9.0]  # Valores base
            
            ax.bar(categories, values, color=['#667eea', '#764ba2', '#f093fb'])
            ax.set_ylim(0, 10)
            ax.set_ylabel('Calificación')
            ax.set_title('Score de UX')
            
            chart_path = self.output_folder / 'ux_chart.png'
            plt.savefig(chart_path, bbox_inches='tight')
            plt.close()
            
            return Image(str(chart_path), width=4*inch, height=2.5*inch)
        except Exception as e:
            logger.error(f"Error creando gráfica de UX: {e}")
            return None
