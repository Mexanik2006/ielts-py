import nested_admin
from django.contrib import admin
from .models import (
    Exam, ExamAssignment, ReadingPassage, ReadingQuestion,
    ListeningAudio, ListeningQuestion, WritingTask, SpeakingPart, SpeakingSubQuestion, ReadingSubQuestion, ListeningSubQuestion
)

class ReadingSubQuestionInline(nested_admin.NestedStackedInline):
    model = ReadingSubQuestion
    extra = 0
    fields = (
        "text",
        "correct_answer",
        "choice_a", "choice_b", "choice_c", "choice_d", 
        "choice_e", "choice_f", "choice_g", "choice_h",
        "options_list"
    )

    classes = ['reading-subquestion-inline']

class ReadingQuestionInline(nested_admin.NestedStackedInline):
    model = ReadingQuestion
    extra = 0
    fields = (
        "passage",
        "question_type",
        "instruction",
        "start_number",
        "end_number",
    )
    list_display = ['passage', 'question_type']
    inlines = [ReadingSubQuestionInline]

    class Media:
        js = ("js/readingquestion_dynamic.js",)
        css = {
            'all': ("css/readingquestion.css",)
        }

class ReadingPassageInline(nested_admin.NestedStackedInline):
    model = ReadingPassage
    extra = 0
    inlines = [ReadingQuestionInline]


class ListeningSubQuestionInline(nested_admin.NestedStackedInline):
    model = ListeningSubQuestion
    extra = 0
    fields = (
        "text",
        "correct_answer",
        "choice_a", "choice_b", "choice_c", "choice_d"
    )

    classes = ['listening-subquestion-inline']

class ListeningQuestionInline(nested_admin.NestedStackedInline):
    model = ListeningQuestion
    extra = 0
    fields = (
        "audio",
        "question_type",
        "start_number",
        "end_number",
    )
    inlines = [ListeningSubQuestionInline]
    list_display = ['audio', 'question_type']

    class Media:
        js = ("js/listeningquestion_dynamic.js",)
        css = {
            'all': ("css/readingquestion.css",)
        }

class ListeningAudioInline(nested_admin.NestedStackedInline):
    model = ListeningAudio
    extra = 0
    inlines = [ListeningQuestionInline]

class WritingTaskInline(nested_admin.NestedStackedInline):
    model = WritingTask
    extra = 0
    fields = ('task_type', 'title', 'description', 'image', 'min_words', 'time_limit')

    class Media:
        js = ('js/writingtask_dynamic.js',)

class SpeakingSubQuestionInline(nested_admin.NestedStackedInline):
    model = SpeakingSubQuestion
    extra = 1
    fields = ['kind', 'text']
    verbose_name = "Question"
    verbose_name_plural = "Questions"

class SpeakingPartInline(nested_admin.NestedStackedInline):
    model = SpeakingPart
    inlines = [SpeakingSubQuestionInline]
    extra = 0
    fields = ['part_type', 'title', 'subtitle']

    class Media:
        js = ('js/speakingpart_dynamic.js',)

@admin.register(Exam)
class ExamAdmin(nested_admin.NestedModelAdmin):
    list_display = ['title', 'section_type', 'time_limit', 'is_published', 'created_at']
    list_filter = ['section_type', 'is_published', 'created_at']
    search_fields = ['title', 'description']

    def get_inline_instances(self, request, obj=None):
        if not obj:
            return []
        if obj.section_type == Exam.READING:
            return [ReadingPassageInline(self.model, self.admin_site)]
        elif obj.section_type == Exam.LISTENING:
            return [ListeningAudioInline(self.model, self.admin_site)]
        elif obj.section_type == Exam.WRITING:
            return [WritingTaskInline(self.model, self.admin_site)]
        elif obj.section_type == Exam.SPEAKING:
            return [SpeakingPartInline(self.model, self.admin_site)]
        return []


@admin.register(ExamAssignment)
class ExamAssignmentAdmin(admin.ModelAdmin):
    list_display = ['exam', 'group', 'all_groups', 'assigned_at']
    list_filter = ['all_groups', 'assigned_at', 'exam__section_type']
    search_fields = ['exam__title', 'group__name']
