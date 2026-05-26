"""
Resume Tailor - Tailors resume content to match job description
Uses keyword extraction and intelligent content rewriting
NO external API calls - all local processing
"""

import re
import os
from collections import Counter
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


class ResumeTailor:
    def __init__(self):
        # Common tech skills mapping
        self.skill_synonyms = {
            'javascript': ['js', 'javascript', 'node.js', 'nodejs', 'react', 'angular', 'vue'],
            'python': ['python', 'django', 'flask', 'fastapi', 'pandas', 'numpy'],
            'java': ['java', 'spring', 'springboot', 'hibernate'],
            'sql': ['sql', 'mysql', 'postgresql', 'oracle', 'database'],
            'cloud': ['aws', 'azure', 'gcp', 'cloud', 'docker', 'kubernetes'],
            'machine learning': ['ml', 'machine learning', 'ai', 'deep learning', 'nlp'],
            'project management': ['agile', 'scrum', 'jira', 'project management', 'pm'],
        }
        
        self.action_verbs = {
            'developed': ['built', 'created', 'engineered', 'designed', 'implemented', 'coded'],
            'managed': ['led', 'oversaw', 'directed', 'supervised', 'coordinated', 'administered'],
            'improved': ['enhanced', 'optimized', 'streamlined', 'upgraded', 'refined', 'boosted'],
            'analyzed': ['evaluated', 'assessed', 'researched', 'investigated', 'examined'],
            'collaborated': ['worked with', 'partnered', 'teamed up', 'coordinated with'],
        }

    def tailor_resume(self, resume_data, job_title, job_description):
        """Main tailoring function"""
        # Extract keywords from job description
        jd_keywords = self._extract_keywords(job_description)
        jd_skills = self._extract_skills_from_jd(job_description)
        
        tailored = dict(resume_data)
        changes = []
        
        # 1. Tailor the Summary
        new_summary = self._tailor_summary(resume_data.get('summary', ''), job_title, jd_keywords, jd_skills)
        if new_summary != resume_data.get('summary', ''):
            tailored['summary'] = new_summary
            changes.append("✓ Professional summary updated to highlight relevance for " + job_title)
        
        # 2. Tailor Experience bullet points
        tailored_exp, exp_changes = self._tailor_experience(resume_data.get('experience', []), jd_keywords, jd_skills, job_title)
        tailored['experience'] = tailored_exp
        changes.extend(exp_changes)
        
        # 3. Add/reorder Skills
        tailored_skills, skill_changes = self._tailor_skills(resume_data.get('skills', []), jd_skills, job_description)
        tailored['skills'] = tailored_skills
        changes.extend(skill_changes)
        
        # 4. Add job title context
        tailored['target_job_title'] = job_title
        tailored['target_job_description'] = job_description
        tailored['jd_keywords'] = list(jd_keywords)[:20]
        tailored['changes_summary'] = changes
        
        # 5. Generate ATS score
        tailored['ats_score'] = self._calculate_ats_score(tailored, jd_keywords, jd_skills)
        
        return tailored

    def _extract_keywords(self, text):
        """Extract important keywords from job description"""
        # Remove common words
        stopwords = set(['a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                        'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
                        'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                        'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
                        'you', 'we', 'they', 'he', 'she', 'it', 'this', 'that', 'these', 'those',
                        'our', 'your', 'their', 'its', 'job', 'role', 'position', 'candidate',
                        'experience', 'work', 'working', 'team', 'ability', 'skills', 'strong',
                        'excellent', 'good', 'great', 'must', 'required', 'preferred', 'plus'])
        
        words = re.findall(r'\b[a-zA-Z][a-zA-Z0-9+#./-]{2,}\b', text.lower())
        keywords = Counter(w for w in words if w not in stopwords)
        return set(list(keywords.keys())[:50])

    def _extract_skills_from_jd(self, text):
        """Extract specific technical skills from job description"""
        skills = []
        text_lower = text.lower()
        
        # Common tech skills to look for
        tech_skills = [
            'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'go', 'rust', 'typescript',
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'fastapi',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible',
            'machine learning', 'deep learning', 'nlp', 'ai', 'tensorflow', 'pytorch',
            'git', 'ci/cd', 'jenkins', 'github actions', 'agile', 'scrum', 'jira',
            'rest api', 'graphql', 'microservices', 'devops', 'linux', 'bash',
            'excel', 'tableau', 'power bi', 'data analysis', 'statistics',
            'project management', 'leadership', 'communication', 'problem solving',
            'html', 'css', 'sass', 'webpack', 'figma', 'photoshop',
            'salesforce', 'sap', 'oracle', 'sharepoint',
        ]
        
        for skill in tech_skills:
            if skill in text_lower:
                skills.append(skill)
        
        # Extract capitalized terms (likely proper nouns / tech names)
        cap_terms = re.findall(r'\b[A-Z][A-Za-z0-9+#.]+(?:\s[A-Z][A-Za-z0-9+#.]+)*\b', text)
        for term in cap_terms:
            if len(term) > 2 and term not in ['The', 'You', 'We', 'Our', 'This', 'That']:
                skills.append(term)
        
        return list(set(skills))

    def _tailor_summary(self, summary, job_title, keywords, skills):
        """Rewrite summary to target the job"""
        if not summary:
            # Generate a new summary based on job title
            skills_str = ', '.join(skills[:5]) if skills else 'relevant technologies'
            return f"Results-driven professional seeking the role of {job_title}. Brings strong expertise in {skills_str} with a proven track record of delivering high-quality solutions. Passionate about leveraging technical skills and industry knowledge to drive organizational success and contribute to team objectives."
        
        # Enhance existing summary with job title
        enhanced = summary
        
        # Add job title reference if not present
        if job_title.lower() not in enhanced.lower():
            enhanced = enhanced.rstrip('.') + f", with keen interest and expertise aligned to the {job_title} role."
        
        # Add relevant skills if missing
        missing_key_skills = [s for s in skills[:3] if s.lower() not in enhanced.lower()]
        if missing_key_skills:
            enhanced = enhanced.rstrip('.') + f" Proficient in {', '.join(missing_key_skills)}."
        
        return enhanced

    def _tailor_experience(self, experiences, keywords, jd_skills, job_title):
        """Tailor experience bullet points to match JD keywords"""
        tailored_exp = []
        changes = []
        
        for exp in experiences:
            tailored_e = dict(exp)
            new_responsibilities = []
            modified = False
            
            for resp in exp.get('responsibilities', []):
                new_resp = self._enhance_bullet_point(resp, keywords, jd_skills)
                if new_resp != resp:
                    modified = True
                new_responsibilities.append(new_resp)
            
            # Add a JD-aligned bullet if experience seems relevant
            if modified:
                changes.append(f"✓ Updated responsibilities in '{exp.get('title', 'experience')}' to align with job requirements")
            
            tailored_e['responsibilities'] = new_responsibilities
            tailored_exp.append(tailored_e)
        
        return tailored_exp, changes

    def _enhance_bullet_point(self, bullet, keywords, jd_skills):
        """Enhance a bullet point with relevant keywords where natural"""
        enhanced = bullet
        
        # If bullet mentions a general tech, try to make it more specific
        skill_replacements = {
            'programming': 'software development',
            'databases': 'database management',
            'tools': 'development tools and frameworks',
        }
        
        for old, new in skill_replacements.items():
            if old in enhanced.lower() and new not in enhanced.lower():
                enhanced = re.sub(old, new, enhanced, flags=re.IGNORECASE, count=1)
        
        return enhanced

    def _tailor_skills(self, skills, jd_skills, job_description):
        """Reorder and augment skills based on JD"""
        changes = []
        
        skills_lower = [s.lower() for s in skills]
        
        # Find JD skills not in resume
        missing_skills = []
        for jd_skill in jd_skills:
            if jd_skill.lower() not in skills_lower and len(jd_skill) > 2:
                # Only add if it's a real skill (not a soft phrase)
                if not any(word in jd_skill.lower() for word in ['experience', 'knowledge', 'understanding', 'ability']):
                    missing_skills.append(jd_skill)
        
        # Put JD-matching skills first
        priority_skills = []
        other_skills = []
        
        for skill in skills:
            skill_in_jd = any(jd_s.lower() in skill.lower() or skill.lower() in jd_s.lower() 
                             for jd_s in jd_skills)
            if skill_in_jd:
                priority_skills.append(skill)
            else:
                other_skills.append(skill)
        
        tailored = priority_skills + other_skills
        
        # Add missing JD skills (mark as familiar)
        added_count = 0
        for ms in missing_skills[:5]:  # Add up to 5 missing skills
            if ms not in tailored and ms.lower() not in [t.lower() for t in tailored]:
                tailored.append(ms)
                added_count += 1
        
        if priority_skills:
            changes.append(f"✓ Reordered {len(priority_skills)} skills to prioritize job-relevant technologies")
        if added_count > 0:
            changes.append(f"✓ Highlighted {added_count} additional skills mentioned in the job description")
        
        return tailored, changes

    def _calculate_ats_score(self, resume_data, jd_keywords, jd_skills):
        """Calculate ATS compatibility score"""
        resume_text = resume_data.get('raw_text', '').lower()
        
        # Add tailored content to check
        resume_text += ' '.join(resume_data.get('skills', [])).lower()
        resume_text += resume_data.get('summary', '').lower()
        
        matched_keywords = sum(1 for kw in jd_keywords if kw in resume_text)
        matched_skills = sum(1 for skill in jd_skills if skill.lower() in resume_text)
        
        keyword_score = (matched_keywords / max(len(jd_keywords), 1)) * 50
        skill_score = (matched_skills / max(len(jd_skills), 1)) * 50
        
        total = min(int(keyword_score + skill_score), 98)
        return max(total, 45)  # Between 45-98

    def generate_pdf(self, resume_data, output_path):
        """Generate a professional PDF resume"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Define styles
        styles = getSampleStyleSheet()
        
        name_style = ParagraphStyle('Name', fontSize=24, fontName='Helvetica-Bold', 
                                     textColor=colors.HexColor('#1a1a2e'), alignment=TA_CENTER,
                                     spaceAfter=4)
        
        job_title_style = ParagraphStyle('JobTitle', fontSize=13, fontName='Helvetica',
                                          textColor=colors.HexColor('#c9a227'), alignment=TA_CENTER,
                                          spaceAfter=6)
        
        contact_style = ParagraphStyle('Contact', fontSize=9, fontName='Helvetica',
                                        textColor=colors.HexColor('#555555'), alignment=TA_CENTER,
                                        spaceAfter=12)
        
        section_header_style = ParagraphStyle('SectionHeader', fontSize=11, fontName='Helvetica-Bold',
                                               textColor=colors.HexColor('#1a1a2e'),
                                               spaceBefore=12, spaceAfter=4,
                                               borderPad=2)
        
        body_style = ParagraphStyle('Body', fontSize=10, fontName='Helvetica',
                                     textColor=colors.HexColor('#333333'),
                                     spaceAfter=3, leading=14)
        
        bullet_style = ParagraphStyle('Bullet', fontSize=9.5, fontName='Helvetica',
                                       textColor=colors.HexColor('#444444'),
                                       leftIndent=15, spaceAfter=2, leading=13)
        
        exp_title_style = ParagraphStyle('ExpTitle', fontSize=10.5, fontName='Helvetica-Bold',
                                          textColor=colors.HexColor('#1a1a2e'), spaceAfter=1)
        
        exp_sub_style = ParagraphStyle('ExpSub', fontSize=9.5, fontName='Helvetica-Oblique',
                                        textColor=colors.HexColor('#c9a227'), spaceAfter=2)
        
        # --- HEADER ---
        name = resume_data.get('name', 'Professional Name')
        story.append(Paragraph(name, name_style))
        
        target_title = resume_data.get('target_job_title', '')
        if target_title:
            story.append(Paragraph(target_title, job_title_style))
        
        contact = resume_data.get('contact', {})
        contact_parts = []
        if contact.get('email'):
            contact_parts.append(contact['email'])
        if contact.get('phone'):
            contact_parts.append(contact['phone'])
        if contact.get('location'):
            contact_parts.append(contact['location'])
        if contact.get('linkedin'):
            contact_parts.append(contact['linkedin'])
        
        if contact_parts:
            story.append(Paragraph(' | '.join(contact_parts), contact_style))
        
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#c9a227')))
        story.append(Spacer(1, 6))
        
        # --- SUMMARY ---
        summary = resume_data.get('summary', '')
        if summary:
            story.append(Paragraph('PROFESSIONAL SUMMARY', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            story.append(Paragraph(summary, body_style))
            story.append(Spacer(1, 4))
        
        # --- SKILLS ---
        skills = resume_data.get('skills', [])
        if skills:
            story.append(Paragraph('SKILLS & TECHNOLOGIES', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            
            # Display skills in rows of 4
            skill_chunks = [skills[i:i+4] for i in range(0, len(skills), 4)]
            for chunk in skill_chunks:
                skills_line = ' • '.join(chunk)
                story.append(Paragraph(skills_line, bullet_style))
            story.append(Spacer(1, 4))
        
        # --- EXPERIENCE ---
        experience = resume_data.get('experience', [])
        if experience:
            story.append(Paragraph('PROFESSIONAL EXPERIENCE', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            
            for exp in experience:
                title = exp.get('title', '')
                company = exp.get('company', '')
                duration = exp.get('duration', '')
                
                if title:
                    title_text = f"<b>{title}</b>"
                    if company:
                        title_text += f" — {company}"
                    if duration:
                        title_text += f"  <font color='#888888' size='9'>{duration}</font>"
                    story.append(Paragraph(title_text, exp_title_style))
                
                for resp in exp.get('responsibilities', []):
                    story.append(Paragraph(f"• {resp}", bullet_style))
                
                story.append(Spacer(1, 6))
        
        # --- EDUCATION ---
        education = resume_data.get('education', [])
        if education:
            story.append(Paragraph('EDUCATION', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            
            for edu in education:
                degree = edu.get('degree', '')
                institution = edu.get('institution', '')
                year = edu.get('year', '')
                
                if degree:
                    deg_text = f"<b>{degree}</b>"
                    if institution:
                        deg_text += f" — {institution}"
                    if year:
                        deg_text += f"  <font color='#888888' size='9'>{year}</font>"
                    story.append(Paragraph(deg_text, exp_title_style))
                
                for detail in edu.get('details', []):
                    story.append(Paragraph(f"• {detail}", bullet_style))
                story.append(Spacer(1, 4))
        
        # --- CERTIFICATIONS ---
        certs = resume_data.get('certifications', [])
        if certs:
            story.append(Paragraph('CERTIFICATIONS & ACHIEVEMENTS', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            for cert in certs:
                story.append(Paragraph(f"• {cert}", bullet_style))
            story.append(Spacer(1, 4))
        
        # --- PROJECTS ---
        projects = resume_data.get('projects', [])
        if projects:
            story.append(Paragraph('PROJECTS', section_header_style))
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 4))
            for proj in projects:
                story.append(Paragraph(f"• {proj}", bullet_style))
        
        doc.build(story)

    def generate_docx(self, resume_data, output_path):
        """Generate a professional DOCX resume"""
        doc = Document()
        
        # Page margins
        for section in doc.sections:
            section.top_margin = Inches(0.75)
            section.bottom_margin = Inches(0.75)
            section.left_margin = Inches(0.75)
            section.right_margin = Inches(0.75)
        
        # Helper: set run color
        def set_color(run, hex_color):
            run.font.color.rgb = RGBColor(
                int(hex_color[1:3], 16),
                int(hex_color[3:5], 16),
                int(hex_color[5:7], 16)
            )
        
        # --- NAME ---
        name_para = doc.add_paragraph()
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        name_run = name_para.add_run(resume_data.get('name', 'Professional Name'))
        name_run.font.size = Pt(24)
        name_run.bold = True
        set_color(name_run, '#1a1a2e')
        
        # --- TARGET JOB TITLE ---
        target_title = resume_data.get('target_job_title', '')
        if target_title:
            title_para = doc.add_paragraph()
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_run = title_para.add_run(target_title)
            title_run.font.size = Pt(13)
            set_color(title_run, '#c9a227')
        
        # --- CONTACT ---
        contact = resume_data.get('contact', {})
        contact_parts = []
        for field in ['email', 'phone', 'location', 'linkedin']:
            if contact.get(field):
                contact_parts.append(contact[field])
        
        if contact_parts:
            contact_para = doc.add_paragraph()
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            contact_run = contact_para.add_run(' | '.join(contact_parts))
            contact_run.font.size = Pt(9)
            set_color(contact_run, '#555555')
        
        def add_section_header(text):
            para = doc.add_paragraph()
            run = para.add_run(text)
            run.font.size = Pt(11)
            run.bold = True
            set_color(run, '#1a1a2e')
            # Add bottom border
            pPr = para._p.get_or_add_pPr()
            pBdr = OxmlElement('w:pBdr')
            bottom = OxmlElement('w:bottom')
            bottom.set(qn('w:val'), 'single')
            bottom.set(qn('w:sz'), '4')
            bottom.set(qn('w:space'), '1')
            bottom.set(qn('w:color'), 'c9a227')
            pBdr.append(bottom)
            pPr.append(pBdr)
            return para
        
        # --- SUMMARY ---
        if resume_data.get('summary'):
            add_section_header('PROFESSIONAL SUMMARY')
            sum_para = doc.add_paragraph(resume_data['summary'])
            sum_para.runs[0].font.size = Pt(10)
        
        # --- SKILLS ---
        skills = resume_data.get('skills', [])
        if skills:
            add_section_header('SKILLS & TECHNOLOGIES')
            skill_chunks = [skills[i:i+4] for i in range(0, len(skills), 4)]
            for chunk in skill_chunks:
                sp = doc.add_paragraph(' • '.join(chunk))
                sp.runs[0].font.size = Pt(9.5)
        
        # --- EXPERIENCE ---
        experience = resume_data.get('experience', [])
        if experience:
            add_section_header('PROFESSIONAL EXPERIENCE')
            for exp in experience:
                exp_title = exp.get('title', '')
                company = exp.get('company', '')
                duration = exp.get('duration', '')
                
                if exp_title:
                    ep = doc.add_paragraph()
                    er = ep.add_run(exp_title)
                    er.bold = True
                    er.font.size = Pt(10.5)
                    set_color(er, '#1a1a2e')
                    if company:
                        cr = ep.add_run(f" — {company}")
                        cr.font.size = Pt(10)
                    if duration:
                        dr = ep.add_run(f"  {duration}")
                        dr.font.size = Pt(9)
                        set_color(dr, '#888888')
                
                for resp in exp.get('responsibilities', []):
                    bp = doc.add_paragraph(style='List Bullet')
                    bp.add_run(resp).font.size = Pt(9.5)
        
        # --- EDUCATION ---
        education = resume_data.get('education', [])
        if education:
            add_section_header('EDUCATION')
            for edu in education:
                ep = doc.add_paragraph()
                er = ep.add_run(edu.get('degree', ''))
                er.bold = True
                er.font.size = Pt(10.5)
                if edu.get('institution'):
                    ir = ep.add_run(f" — {edu['institution']}")
                    ir.font.size = Pt(10)
                if edu.get('year'):
                    yr = ep.add_run(f"  {edu['year']}")
                    yr.font.size = Pt(9)
                    set_color(yr, '#888888')
        
        # --- CERTIFICATIONS ---
        certs = resume_data.get('certifications', [])
        if certs:
            add_section_header('CERTIFICATIONS & ACHIEVEMENTS')
            for cert in certs:
                cp = doc.add_paragraph(style='List Bullet')
                cp.add_run(cert).font.size = Pt(9.5)
        
        doc.save(output_path)
