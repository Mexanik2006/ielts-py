; (() => {
    var $ = window.jQuery // Declare jQuery variable

    if (!$)
        return setTimeout(() => {
            updateReadingSubQuestions(updateReadingSubQuestions)
        }, 100)

    // Function to get field configuration for each question type
    function getFieldConfig(questionType) {
        const configs = {
            mcq: {
                fields: ["text", "correct_answer", "choice_a", "choice_b", "choice_c", "choice_d"],
                labels: {
                    text: "Question",
                    correct_answer: "Correct Answer (A/B/C/D)",
                },
                placeholders: {
                    correct_answer: "A/B/C/D",
                },
                selectOptions: {
                    correct_answer: ["A", "B", "C", "D"],
                },
            },
            true_false_not_given: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Statement",
                    correct_answer: "Answer (True/False/Not Given)",
                },
                placeholders: {
                    correct_answer: "True/False/Not Given",
                },
                selectOptions: {
                    correct_answer: ["True", "False", "Not Given"],
                },
            },
            yes_no_not_given: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Statement",
                    correct_answer: "Answer (Yes/No/Not Given)",
                },
                placeholders: {
                    correct_answer: "Yes/No/Not Given",
                },
                selectOptions: {
                    correct_answer: ["Yes", "No", "Not Given"],
                },
            },
            fill_blank: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Sentence with Blank",
                    correct_answer: "Missing Word/Phrase",
                },
                placeholders: {
                    correct_answer: "Enter missing word/phrase",
                },
            },
            matching_headings: {
                fields: ["text", "correct_answer", "options_list"],
                labels: {
                    text: "Paragraph/Section",
                    correct_answer: "Heading Number/Letter",
                    options_list: "List of Headings (one per line)",
                },
                placeholders: {
                    correct_answer: "i, ii, iii or A, B, C",
                    options_list: "Enter headings separated by new lines",
                },
                selectOptions: {
                    correct_answer: [
                        "i",
                        "ii",
                        "iii",
                        "iv",
                        "v",
                        "vi",
                        "vii",
                        "viii",
                        "ix",
                        "x",
                        "A",
                        "B",
                        "C",
                        "D",
                        "E",
                        "F",
                        "G",
                        "H",
                    ],
                },
            },
            matching_information: {
                fields: ["text", "correct_answer", "options_list"],
                labels: {
                    text: "Information/Statement",
                    correct_answer: "Paragraph Letter",
                    options_list: "Paragraph Options (A, B, C, etc.)",
                },
                placeholders: {
                    correct_answer: "A/B/C/D/E/F/G",
                    options_list: "A\nB\nC\nD\nE\nF\nG",
                },
                selectOptions: {
                    correct_answer: ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"],
                },
            },
            matching_features: {
                fields: ["text", "correct_answer", "options_list"],
                labels: {
                    text: "Item to Match",
                    correct_answer: "Feature Letter/Number",
                    options_list: "List of Features (one per line)",
                },
                placeholders: {
                    correct_answer: "A/B/C or 1/2/3",
                    options_list: "Enter features separated by new lines",
                },
                selectOptions: {
                    correct_answer: ["A", "B", "C", "D", "E", "F", "G", "H", "1", "2", "3", "4", "5", "6", "7", "8"],
                },
            },
            sentence_completion: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Incomplete Sentence",
                    correct_answer: "Completion (max 3 words)",
                },
                placeholders: {
                    correct_answer: "Maximum 3 words from passage",
                },
            },
            summary_completion: {
                fields: ["text", "correct_answer", "options_list"],
                labels: {
                    text: "Summary with Gap",
                    correct_answer: "Missing Word/Phrase",
                    options_list: "Word Bank (if applicable)",
                },
                placeholders: {
                    correct_answer: "Word or phrase from passage",
                    options_list: "List of words (if word bank provided)",
                },
            },
            note_completion: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Note with Gap",
                    correct_answer: "Missing Information",
                },
                placeholders: {
                    correct_answer: "Word or phrase from passage",
                },
            },
            table_completion: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Table Cell Description",
                    correct_answer: "Missing Information",
                },
                placeholders: {
                    correct_answer: "Word or phrase from passage",
                },
            },
            flow_chart_completion: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Flow Chart Step",
                    correct_answer: "Missing Information",
                },
                placeholders: {
                    correct_answer: "Word or phrase from passage",
                },
            },
            diagram_labeling: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Diagram Part Description",
                    correct_answer: "Label",
                },
                placeholders: {
                    correct_answer: "Word or phrase from passage",
                },
            },
            short_answer: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Question",
                    correct_answer: "Answer (max 3 words)",
                },
                placeholders: {
                    correct_answer: "Maximum 3 words from passage",
                },
            },
        }

        return configs[questionType] || configs["mcq"]
    }

    function convertToSelect($field, options, currentValue) {
        var $input = $field.find('input[id$="-correct_answer"]')
        if ($input.length === 0) return

        var inputId = $input.attr("id")
        var inputName = $input.attr("name")
        var inputClass = $input.attr("class") || ""

        // Create select element
        var $select = $("<select></select>").attr("id", inputId).attr("name", inputName).addClass(inputClass)

        // Add empty option
        $select.append('<option value="">---------</option>')

        // Add options
        options.forEach((option) => {
            var $option = $("<option></option>").attr("value", option).text(option)

            if (currentValue === option) {
                $option.attr("selected", "selected")
            }

            $select.append($option)
        })

        // Replace input with select
        $input.replaceWith($select)
    }

    function convertToInput($field, placeholder, currentValue) {
        var $select = $field.find('select[id$="-correct_answer"]')
        if ($select.length === 0) return

        var selectId = $select.attr("id")
        var selectName = $select.attr("name")
        var selectClass = $select.attr("class") || ""

        // Create input element
        var $input = $('<input type="text">')
            .attr("id", selectId)
            .attr("name", selectName)
            .addClass(selectClass)
            .attr("placeholder", placeholder)
            .val(currentValue)

        // Replace select with input
        $select.replaceWith($input)
    }

    // Function to update subquestion forms based on question type and range
    function updateReadingSubQuestions($questionForm) {
        var questionType = $questionForm.find('select[id$="-question_type"]').val()
        var startNumber = Number.parseInt($questionForm.find('input[id$="-start_number"]').val()) || 0
        var endNumber = Number.parseInt($questionForm.find('input[id$="-end_number"]').val()) || 0

        // Calculate the number of subquestions needed
        var subquestionCount = Math.max(0, endNumber - startNumber + 1)
        if (isNaN(subquestionCount) || subquestionCount <= 0) return

        // Get field configuration for this question type
        var fieldConfig = getFieldConfig(questionType)

        // Update all subquestion forms
        $questionForm
            .find('.djn-group[data-inline-model="exams-readingsubquestion"] .djn-inline-form:not(.djn-empty-form)')
            .each(function (index) {
                var $form = $(this)
                var questionNumber = startNumber + index

                // Hide all optional fields first
                $form
                    .find(
                        ".field-choice_a, .field-choice_b, .field-choice_c, .field-choice_d, .field-choice_e, .field-choice_f, .field-choice_g, .field-choice_h, .field-options_list",
                    )
                    .hide()

                // Show required fields and update labels
                fieldConfig.fields.forEach((fieldName) => {
                    var $field = $form.find(".field-" + fieldName)
                    $field.show()

                    // Update labels
                    if (fieldConfig.labels[fieldName]) {
                        var label = fieldConfig.labels[fieldName]
                        if (fieldName === "text" || fieldName === "correct_answer") {
                            label = label + " " + questionNumber
                        }
                        $field.find("label").text(label)
                    }

                    if (fieldName === "correct_answer") {
                        var currentValue = $field.find("input, select").val() || ""

                        if (fieldConfig.selectOptions && fieldConfig.selectOptions[fieldName]) {
                            // Convert to select dropdown
                            convertToSelect($field, fieldConfig.selectOptions[fieldName], currentValue)
                        } else {
                            // Convert to input field
                            var placeholder = fieldConfig.placeholders[fieldName] || ""
                            convertToInput($field, placeholder, currentValue)
                        }
                    } else {
                        // Update placeholders for other fields
                        if (fieldConfig.placeholders[fieldName]) {
                            $field.find("input, textarea").attr("placeholder", fieldConfig.placeholders[fieldName])
                        }
                    }
                })

                // Update the question number in the title
                var $title = $form.find("h3.djn-drag-handler")
                if ($title.length === 0) {
                    $form.prepend(
                        '<h3 class="djn-drag-handler"><b>Reading sub question:</b>&nbsp;<span class="inline_label">#' +
                        questionNumber +
                        "</span>" +
                        '<span><a class="inline-deletelink djn-remove-handler djn-level-3 djn-model-exams-readingsubquestion" href="javascript:void(0)">Remove</a></span></h3>',
                    )
                } else {
                    $title.find(".inline_label").text("#" + questionNumber)
                }
            })
    }

    // Initialize when document is ready
    $(document).ready(() => {
        // Bind change events to question type, start number, and end number fields
        $(document).on(
            "change",
            'select[id$="-question_type"], input[id$="-start_number"], input[id$="-end_number"]',
            function () {
                var $questionForm = $(this).closest(".djn-inline-form")
                // Only update if we have existing subquestions (after save)
                if (
                    $questionForm.find(
                        '.djn-group[data-inline-model="exams-readingsubquestion"] .djn-inline-form:not(.djn-empty-form)',
                    ).length > 0
                ) {
                    updateReadingSubQuestions($questionForm)
                }
            },
        )

        // Initial update for all existing question forms
        $('.djn-group[data-inline-model="exams-readingquestion"] .djn-inline-form:not(.djn-empty-form)').each(function () {
            updateReadingSubQuestions($(this))
        })
    })

    // Handle dynamically added forms
    $(document).on("formset:added", (event, $row, formsetName) => {
        if (formsetName && formsetName.indexOf("questions") > -1) {
            // Set default values for new question forms
            $row.find('select[id$="-question_type"]').val("mcq")
            $row.find('input[id$="-start_number"]').val("1")
            $row.find('input[id$="-end_number"]').val("1")

            // Bind events to new form
            $row
                .find('select[id$="-question_type"], input[id$="-start_number"], input[id$="-end_number"]')
                .on("change", function () {
                    var $questionForm = $(this).closest(".djn-inline-form")
                    if (
                        $questionForm.find(
                            '.djn-group[data-inline-model="exams-readingsubquestion"] .djn-inline-form:not(.djn-empty-form)',
                        ).length > 0
                    ) {
                        updateReadingSubQuestions($questionForm)
                    }
                })
        }
    })
})(window.django ? window.django.jQuery : window.jQuery)
