"""C 문의 — Test/checklist.md §7"""

from django.apps import apps
from django.core import mail

from Test.helpers.data import LegacySiteTestCase
from Test.helpers import pages

GOOD = {'subject': 'Hi', 'your_name': 'Kim', 'your_email': 'k@example.com', 'purpose': 'Comment', 'body': 'Hello'}


class ContactFeatures(LegacySiteTestCase):
    AREA = 'contact'

    def submissions(self):
        return apps.get_model('wagtailforms', 'FormSubmission').objects.count()

    def post(self, data):
        return self.client.post('/contact-us/', data)

    # 문의 화면에 안내문과 입력칸 5개가 보인다
    def test_c1_form_shows_intro_and_five_fields(self):
        html = pages.body_text(self.client.get('/contact-us/'))
        lines = pages.main_lines(html)
        self.expect('C1', {'intro': [l[:60] for l in lines if l.startswith("We'd love to hear")],
                           'fields': pages.form_fields(html),
                           'labels': [l for l in lines if l in ('Subject', 'Your Name', 'Your Email', 'Purpose', 'Body')]},
                    '문의 화면')

    # 올바르게 보내면 감사 화면이 뜬다
    def test_c2_valid_post_shows_thanks(self):
        r = self.post(GOOD)
        self.expect('C2', {'status': r.status_code, 'lines': pages.main_lines(pages.body_text(r))}, '감사 화면')

    # 보낸 문의가 저장된다
    def test_c3_valid_post_is_saved(self):
        before = self.submissions()
        self.post(GOOD)
        self.expect('C3', {'before': before, 'after': self.submissions()}, '저장된 문의 수')

    # 보낸 문의가 메일로 나간다
    def test_c4_valid_post_sends_mail(self):
        self.post(GOOD)
        self.expect('C4', [{'subject': m.subject, 'to': m.to, 'from': m.from_email} for m in mail.outbox], '나간 메일')

    # 빈칸·잘못된 메일로 보내면 같은 화면에 오류가 뜬다
    def test_c5_invalid_post_shows_errors(self):
        before = self.submissions()
        r = self.post({'subject': '', 'your_name': '', 'your_email': 'bad', 'purpose': 'Comment', 'body': ''})
        lines = pages.main_lines(pages.body_text(r))
        self.expect('C5', {'status': r.status_code, 'error_lines': [l for l in lines if 'required' in l or 'valid' in l],
                           'thanks_shown': 'Thanks!' in lines, 'saved_delta': self.submissions() - before,
                           'mails': len(mail.outbox)}, '잘못된 입력')

    # 선택지에 없는 목적은 받지 않는다
    def test_c6_unknown_purpose_is_rejected(self):
        before = self.submissions()
        r = self.post(dict(GOOD, purpose='Bogus'))
        lines = pages.main_lines(pages.body_text(r))
        self.expect('C6', {'status': r.status_code, 'thanks_shown': 'Thanks!' in lines,
                           'saved_delta': self.submissions() - before, 'mails': len(mail.outbox)}, '없는 목적')
