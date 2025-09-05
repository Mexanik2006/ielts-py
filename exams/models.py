from django.db import models
from django.contrib.auth.models import User
from groups.models import Group
from django.core.exceptions import ValidationError


class Exam(models.Model):
    LISTENING = "listening"
    READING = "reading"
    WRITING = "writing"
    SPEAKING = "speaking"

    SECTION_TYPES = [
        (LISTENING, "Listening"),
        (READING, "Reading"),
        (WRITING, "Writing"),
        (SPEAKING, "Speaking"),
    ]

    title = models.CharField(max_length=255)
    section_type = models.CharField(max_length=20, choices=SECTION_TYPES)
    description = models.TextField(blank=True)
    time_limit = models.PositiveIntegerField(default=60, help_text="Time in minutes")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_section_type_display()})"


class ExamAssignment(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='assignments')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, blank=True, null=True)
    all_groups = models.BooleanField(default=False)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['exam', 'group']

    def __str__(self):
        if self.all_groups:
            return f"{self.exam.title} - All Groups"
        return f"{self.exam.title} - {self.group.name}"


# Reading Models
class ReadingPassage(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="reading_passages")
    title = models.CharField(max_length=255)
    subtitle = models.TextField(blank=True)
    content = models.TextField()
    time = models.PositiveIntegerField(default=20, blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.exam.title} - Passage {self.order}: {self.title}"


class ReadingQuestion(models.Model):
    MULTIPLE_CHOICE = "mcq"
    TRUE_FALSE_NOT_GIVEN = "true_false_not_given"
    YES_NO_NOT_GIVEN = "yes_no_not_given"
    FILL_BLANK = "fill_blank"
    MATCHING_HEADINGS = "matching_headings"
    MATCHING_INFORMATION = "matching_information"
    MATCHING_FEATURES = "matching_features"
    SENTENCE_COMPLETION = "sentence_completion"
    SUMMARY_COMPLETION = "summary_completion"
    NOTE_COMPLETION = "note_completion"
    TABLE_COMPLETION = "table_completion"
    FLOW_CHART_COMPLETION = "flow_chart_completion"
    DIAGRAM_LABELING = "diagram_labeling"
    SHORT_ANSWER = "short_answer"

    QUESTION_TYPES = [
        (MULTIPLE_CHOICE, "Multiple Choice"),
        (TRUE_FALSE_NOT_GIVEN, "True/False/Not Given"),
        (YES_NO_NOT_GIVEN, "Yes/No/Not Given"),
        (FILL_BLANK, "Fill in the Blank"),
        (MATCHING_HEADINGS, "Matching Headings"),
        (MATCHING_INFORMATION, "Matching Information"),
        (MATCHING_FEATURES, "Matching Features"),
        (SENTENCE_COMPLETION, "Sentence Completion"),
        (SUMMARY_COMPLETION, "Summary Completion"),
        (NOTE_COMPLETION, "Note Completion"),
        (TABLE_COMPLETION, "Table Completion"),
        (FLOW_CHART_COMPLETION, "Flow Chart Completion"),
        (DIAGRAM_LABELING, "Diagram Labeling"),
        (SHORT_ANSWER, "Short Answer Questions"),
    ]

    passage = models.ForeignKey(ReadingPassage, on_delete=models.CASCADE, related_name="questions")
    question_type = models.CharField(max_length=30, choices=QUESTION_TYPES, default=MULTIPLE_CHOICE)
    start_number = models.PositiveIntegerField(blank=True, null=True)
    end_number = models.PositiveIntegerField(blank=True, null=True)
    
    instruction = models.TextField(blank=True, help_text="Instructions for matching questions, etc.")

    def __str__(self):
        return f"Q{self.start_number}-{self.end_number}: {self.get_question_type_display()}"

    def clean(self):
        super().clean()
        if self.start_number and self.end_number and self.start_number > self.end_number:
            raise ValidationError("Start number cannot be greater than end number")

    def save(self, *args, **kwargs):
        # Avval start va end raqamni to'g'rilaymiz
        if self.start_number and not self.end_number:
            self.end_number = self.start_number
        elif self.start_number and self.end_number and self.start_number > self.end_number:
            self.end_number = self.start_number

        # ✅ Avval parent obyektni saqlash
        super().save(*args, **kwargs)

        # ✅ Endi subquestions yaratamiz (faqat ID mavjud bo'lgandan keyin)
        if self.start_number and self.end_number:
            required_count = self.end_number - self.start_number + 1
            existing_subs = list(self.subquestions.all())

            # Remove extra subquestions if count decreased
            if len(existing_subs) > required_count:
                for sub in existing_subs[required_count:]:
                    sub.delete()

            # Add missing subquestions
            for i in range(len(existing_subs), required_count):
                ReadingSubQuestion.objects.create(
                    questions=self,
                    text=f"Question {self.start_number + i}"
                )


class ReadingSubQuestion(models.Model):
    questions = models.ForeignKey(ReadingQuestion, on_delete=models.CASCADE, related_name="subquestions")
    text = models.TextField()

    # For multiple choice
    choice_a = models.CharField(max_length=255, blank=True, null=True)
    choice_b = models.CharField(max_length=255, blank=True, null=True)
    choice_c = models.CharField(max_length=255, blank=True, null=True)
    choice_d = models.CharField(max_length=255, blank=True, null=True)
    choice_e = models.CharField(max_length=255, blank=True, null=True)
    choice_f = models.CharField(max_length=255, blank=True, null=True)
    choice_g = models.CharField(max_length=255, blank=True, null=True)
    choice_h = models.CharField(max_length=255, blank=True, null=True)

    options_list = models.TextField(blank=True, help_text="For matching questions - list of options separated by new lines")
    
    # Correct answer
    correct_answer = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.text[:50]}... (Answer: {self.correct_answer})"



class ListeningAudio(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="listening_audios")
    audio_file = models.FileField(upload_to="listening/")
    transcript = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.exam.title} - Audio {self.order}"


class ListeningQuestion(models.Model):
    MULTIPLE_CHOICE = "mcq"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"
    MATCHING = "matching"
    PLAN_MAP_DIAGRAM = "plan_map_diagram"
    FORM_NOTE_TABLE_FLOW_CHART = "form_note_table_flow_chart"
    SENTENCE_COMPLETION = "sentence_completion"
    SHORT_ANSWER = "short_answer"

    QUESTION_TYPES = [
        (MULTIPLE_CHOICE, "Multiple Choice"),
        (TRUE_FALSE, "True/False"),
        (FILL_BLANK, "Fill in the Blank"),
        (MATCHING, "Matching"),
        (PLAN_MAP_DIAGRAM, "Plan/Map/Diagram Labeling"),
        (FORM_NOTE_TABLE_FLOW_CHART, "Form/Note/Table/Flow-chart Completion"),
        (SENTENCE_COMPLETION, "Sentence Completion"),
        (SHORT_ANSWER, "Short Answer Questions"),
    ]

    audio = models.ForeignKey(ListeningAudio, on_delete=models.CASCADE, related_name="questions")
    question_type = models.CharField(max_length=30, choices=QUESTION_TYPES, default=MULTIPLE_CHOICE)
    start_number = models.PositiveIntegerField(blank=True, null=True)
    end_number = models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return f"Q{self.start_number}-{self.end_number}: {self.get_question_type_display()}"

    def clean(self):
        super().clean()
        if self.start_number and self.end_number and self.start_number > self.end_number:
            raise ValidationError("Start number cannot be greater than end number")

    def save(self, *args, **kwargs):
        # Ensure end_number is at least start_number
        if self.start_number and not self.end_number:
            self.end_number = self.start_number
        elif self.start_number and self.end_number and self.start_number > self.end_number:
            self.end_number = self.start_number

        super().save(*args, **kwargs)

        # Create or update subquestions based on the range
        if self.start_number and self.end_number:
            current_subquestions = list(self.subquestions.all())
            required_count = self.end_number - self.start_number + 1

            # Remove extra subquestions
            if len(current_subquestions) > required_count:
                for subquestion in current_subquestions[required_count:]:
                    subquestion.delete()

            # Add missing subquestions
            for i in range(len(current_subquestions), required_count):
                ListeningSubQuestion.objects.create(
                    questions=self,
                    text=f"Question {self.start_number + i}"
                )


class ListeningSubQuestion(models.Model):
    questions = models.ForeignKey(ListeningQuestion, on_delete=models.CASCADE, related_name="subquestions")
    text = models.TextField()

    # For multiple choice
    choice_a = models.CharField(max_length=255, blank=True, null=True)
    choice_b = models.CharField(max_length=255, blank=True, null=True)
    choice_c = models.CharField(max_length=255, blank=True, null=True)
    choice_d = models.CharField(max_length=255, blank=True, null=True)

    # Correct answer
    correct_answer = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.text[:50]}... (Answer: {self.correct_answer})"



# Writing Models
class WritingTask(models.Model):
    TASK1 = "task1"
    TASK2 = "task2"

    TASK_TYPES = [
        (TASK1, "Task 1"),
        (TASK2, "Task 2"),
    ]

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="writing_tasks")
    task_type = models.CharField(max_length=20, choices=TASK_TYPES, default=TASK1)
    title = models.CharField(max_length=255)
    description = models.TextField()
    image = models.ImageField(upload_to="writing_images/", blank=True, null=True)
    min_words = models.IntegerField(default=150)
    time_limit = models.PositiveIntegerField(default=20, help_text="Time in minutes")

    def __str__(self):
        return f"{self.exam.title} - {self.get_task_type_display()}: {self.title}"


# Speaking Models
class SpeakingPart(models.Model):
    PART1 = "part1"
    PART2 = "part2"
    PART3 = "part3"

    PART_TYPES = [
        (PART1, "Part 1"),
        (PART2, "Part 2"),
        (PART3, "Part 3"),
    ]

    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="speaking_parts")
    part_type = models.CharField(max_length=20, choices=PART_TYPES)
    title = models.CharField(max_length=300)
    subtitle = models.CharField(max_length=300, blank=True)
    questions = models.TextField(help_text="Enter questions separated by new lines")
    time_limit = models.PositiveIntegerField(default=5, help_text="Time in minutes")

    def __str__(self):
        return f"{self.exam.title} - {self.get_part_type_display()}: {self.title}"


class SpeakingSubQuestion(models.Model):
    part = models.ForeignKey(SpeakingPart, on_delete=models.CASCADE, related_name="sub_questions")
    text = models.TextField()
    kind = models.CharField(
        max_length=20,
        choices=[('part1', 'Part1 question'), ('part2', 'Part2 you should say'), ('part3', 'Part3 sub question')],
        default='part1'
    )

    def __str__(self):
        return f"{self.part} - {self.text[:50]}"
