"""
Resume Processor - Parses PDF, DOCX, TXT resumes
Extracts structured data: contact info, summary, experience, education, skills
"""

import re
import os


class ResumeProcessor:
    def __init__(self):
        self.section_headers = {
            'summary': ['summary', 'objective', 'profile', 'about', 'overview', 'professional summary', 'career objective'],
            'experience': ['experience', 'work experience', 'employment', 'work history', 'professional experience', 'career history'],
            'education': ['education', 'academic', 'qualifications', 'academic background', 'educational background'],
            'skills': ['skills', 'technical skills', 'core competencies', 'competencies', 'expertise', 'technologies', 'tools'],
            'projects': ['projects', 'key projects', 'notable projects', 'personal projects'],
            'certifications': ['certifications', 'certificates', 'licenses', 'credentials', 'achievements', 'awards'],
            'languages': ['languages', 'language proficiency'],
            'hobbies': ['hobbies', 'interests', 'activities'],
        }

    def parse_resume(self, filepath, ext):
        """Parse resume from file"""
        if ext == 'pdf':
            text = self._extract_pdf(filepath)
        elif ext in ['docx', 'doc']:
            text = self._extract_docx(filepath)
        elif ext == 'txt':
            text = self._extract_txt(filepath)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

        return self._parse_text(text)

    def _extract_pdf(self, filepath):
        """Extract text from PDF"""
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except Exception:
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(filepath)
                text = ""
                for page in doc:
                    text += page.get_text() + "\n"
                return text
            except Exception as e:
                raise ValueError(f"Could not extract PDF text: {e}")

    def _extract_docx(self, filepath):
        """Extract text from DOCX"""
        from docx import Document
        doc = Document(filepath)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
        return text

    def _extract_txt(self, filepath):
        """Extract text from TXT"""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    def _parse_text(self, text):
        """Parse extracted text into structured data"""
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        data = {
            'raw_text': text,
            'contact': self._extract_contact(text),
            'name': self._extract_name(lines),
            'summary': '',
            'experience': [],
            'education': [],
            'skills': [],
            'projects': [],
            'certifications': [],
            'languages': [],
            'hobbies': [],
            'sections_raw': {}
        }
        
        # Split into sections
        sections = self._split_sections(lines)
        data['sections_raw'] = sections
        
        # Parse each section
        for section_type, headers in self.section_headers.items():
            for header in headers:
                if header in sections:
                    content = sections[header]
                    if section_type == 'summary':
                        data['summary'] = ' '.join(content)
                    elif section_type == 'experience':
                        data['experience'] = self._parse_experience(content)
                    elif section_type == 'education':
                        data['education'] = self._parse_education(content)
                    elif section_type == 'skills':
                        data['skills'] = self._parse_skills(content)
                    elif section_type == 'projects':
                        data['projects'] = self._parse_list_items(content)
                    elif section_type == 'certifications':
                        data['certifications'] = self._parse_list_items(content)
                    elif section_type == 'languages':
                        data['languages'] = self._parse_list_items(content)
                    elif section_type == 'hobbies':
                        data['hobbies'] = self._parse_list_items(content)
                    break

        return data

    def _extract_contact(self, text):
        """Extract contact information"""
        contact = {}
        
        # Email
        email_match = re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
        if email_match:
            contact['email'] = email_match.group()
        
        # Phone
        phone_match = re.search(r'(\+?\d[\d\s\-().]{8,}\d)', text)
        if phone_match:
            contact['phone'] = phone_match.group().strip()
        
        # LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', text, re.IGNORECASE)
        if linkedin_match:
            contact['linkedin'] = linkedin_match.group()
        
        # GitHub
        github_match = re.search(r'github\.com/[\w-]+', text, re.IGNORECASE)
        if github_match:
            contact['github'] = github_match.group()
        
        # Website/Portfolio
        web_match = re.search(r'(?:portfolio|website|www)\s*:?\s*(https?://[\w./\-]+|[\w-]+\.[\w.]+)', text, re.IGNORECASE)
        if web_match:
            contact['website'] = web_match.group(1)
        
        # Location/Address
        location_match = re.search(r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)*,\s*[A-Z]{2,})', text)
        if location_match:
            contact['location'] = location_match.group()
        
        return contact

    def _extract_name(self, lines):
        """Extract candidate name (usually first non-empty line)"""
        for line in lines[:5]:
            # Name-like: 2-4 words, mostly letters, no special chars
            if re.match(r'^[A-Z][a-zA-Z\s]{3,50}$', line) and len(line.split()) <= 5:
                if not any(kw in line.lower() for kw in ['resume', 'cv', 'curriculum', 'vitae']):
                    return line
        return lines[0] if lines else 'Candidate'

    def _split_sections(self, lines):
        """Split resume text into sections by headers"""
        sections = {}
        current_section = 'header'
        current_content = []
        
        all_headers = []
        for section_type, headers in self.section_headers.items():
            all_headers.extend(headers)
        
        for line in lines:
            line_lower = line.lower().strip(':-•*_# ')
            is_header = False
            
            for header in all_headers:
                if line_lower == header or line_lower.startswith(header + ' ') or line_lower == header + ':':
                    if current_content:
                        sections[current_section] = current_content
                    current_section = header
                    current_content = []
                    is_header = True
                    break
            
            if not is_header:
                current_content.append(line)
        
        if current_content:
            sections[current_section] = current_content
        
        return sections

    def _parse_experience(self, lines):
        """Parse work experience entries"""
        experiences = []
        current_exp = None
        
        for line in lines:
            # Detect job title or company (lines with dates are usually headers)
            if re.search(r'\b(20\d\d|19\d\d|present|current)\b', line, re.IGNORECASE):
                if current_exp:
                    experiences.append(current_exp)
                current_exp = {
                    'title': '',
                    'company': '',
                    'duration': line,
                    'responsibilities': []
                }
                # Try to extract title/company from same line
                parts = re.split(r'\s*[-|@at]\s*', line, maxsplit=2)
                if len(parts) >= 2:
                    current_exp['title'] = parts[0].strip()
                    current_exp['company'] = parts[1].strip()
            elif current_exp:
                if not current_exp['title'] and not re.match(r'^[•\-*]', line):
                    current_exp['title'] = line
                elif not current_exp['company'] and not re.match(r'^[•\-*]', line) and current_exp['title']:
                    current_exp['company'] = line
                else:
                    resp = re.sub(r'^[•\-*\s]+', '', line).strip()
                    if resp:
                        current_exp['responsibilities'].append(resp)
            else:
                current_exp = {
                    'title': line,
                    'company': '',
                    'duration': '',
                    'responsibilities': []
                }
        
        if current_exp:
            experiences.append(current_exp)
        
        return experiences

    def _parse_education(self, lines):
        """Parse education entries"""
        educations = []
        current_edu = None
        
        for line in lines:
            if re.search(r'\b(20\d\d|19\d\d|bachelor|master|phd|b\.?s|m\.?s|b\.?e|m\.?e|b\.?tech|m\.?tech)\b', line, re.IGNORECASE):
                if current_edu:
                    educations.append(current_edu)
                current_edu = {
                    'degree': line,
                    'institution': '',
                    'year': '',
                    'details': []
                }
                year_match = re.search(r'\b(20\d\d|19\d\d)\b', line)
                if year_match:
                    current_edu['year'] = year_match.group()
            elif current_edu:
                if not current_edu['institution']:
                    current_edu['institution'] = line
                else:
                    current_edu['details'].append(line)
            else:
                current_edu = {
                    'degree': line,
                    'institution': '',
                    'year': '',
                    'details': []
                }
        
        if current_edu:
            educations.append(current_edu)
        
        return educations

    def _parse_skills(self, lines):
        """Parse skills into list"""
        skills = []
        for line in lines:
            # Split by common delimiters
            parts = re.split(r'[,|•·;/]', line)
            for part in parts:
                skill = re.sub(r'^[•\-*\s]+', '', part).strip()
                if skill and len(skill) > 1:
                    skills.append(skill)
        return skills

    def _parse_list_items(self, lines):
        """Parse generic list items"""
        items = []
        for line in lines:
            item = re.sub(r'^[•\-*\s]+', '', line).strip()
            if item:
                items.append(item)
        return items
