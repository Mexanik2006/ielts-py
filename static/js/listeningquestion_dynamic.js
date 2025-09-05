; (() => {
    var $ = window.jQuery
    var django = window.django // Declare the django variable
    var args = window.arguments // Declare the arguments variable
    if (!$)
        return setTimeout(() => {
            args.callee()
        }, 100)

    // Function to get field configuration for each listening question type
    function getListeningFieldConfig(questionType) {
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
            true_false: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Statement",
                    correct_answer: "Answer (True/False)",
                },
                placeholders: {
                    correct_answer: "True/False",
                },
                selectOptions: {
                    correct_answer: ["True", "False"],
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
            matching: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Item to Match",
                    correct_answer: "Match Letter/Number",
                },
                placeholders: {
                    correct_answer: "A/B/C or 1/2/3",
                },
                selectOptions: {
                    correct_answer: ["A", "B", "C", "D", "E", "F", "G", "H", "1", "2", "3", "4", "5", "6", "7", "8"],
                },
            },
            plan_map_diagram: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Location/Part Description",
                    correct_answer: "Label",
                },
                placeholders: {
                    correct_answer: "Word or phrase from audio",
                },
            },
            form_note_table_flow_chart: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Field/Gap Description",
                    correct_answer: "Missing Information",
                },
                placeholders: {
                    correct_answer: "Word or phrase from audio",
                },
            },
            sentence_completion: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Incomplete Sentence",
                    correct_answer: "Completion",
                },
                placeholders: {
                    correct_answer: "Word or phrase from audio",
                },
            },
            short_answer: {
                fields: ["text", "correct_answer"],
                labels: {
                    text: "Question",
                    correct_answer: "Answer",
                },
                placeholders: {
                    correct_answer: "Short answer from audio",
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
    function updateListeningSubQuestions($questionForm) {
        var questionType = $questionForm.find('select[id$="-question_type"]').val()
        var startNumber = Number.parseInt($questionForm.find('input[id$="-start_number"]').val()) || 0
        var endNumber = Number.parseInt($questionForm.find('input[id$="-end_number"]').val()) || 0

        // Calculate the number of subquestions needed
        var subquestionCount = Math.max(0, endNumber - startNumber + 1)
        if (isNaN(subquestionCount) || subquestionCount <= 0) return

        // Get field configuration for this question type
        var fieldConfig = getListeningFieldConfig(questionType)

        // Update all subquestion forms
        $questionForm
            .find('.djn-group[data-inline-model="exams-listeningsubquestion"] .djn-inline-form:not(.djn-empty-form)')
            .each(function (index) {
                var $form = $(this)
                var questionNumber = startNumber + index

                // Hide all choice fields first
                $form.find(".field-choice_a, .field-choice_b, .field-choice_c, .field-choice_d").hide()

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
                        '<h3 class="djn-drag-handler"><b>Listening sub question:</b>&nbsp;<span class="inline_label">#' +
                        questionNumber +
                        "</span>" +
                        '<span><a class="inline-deletelink djn-remove-handler djn-level-3 djn-model-exams-listeningsubquestion" href="javascript:void(0)">Remove</a></span></h3>',
                    )
                } else {
                    $title.find(".inline_label").text("#" + questionNumber)
                }
            })
    }

    // Initialize when document is ready
    $(document).ready(() => {
        // Bind change events
        $(document).on(
            "change",
            'select[id$="-question_type"], input[id$="-start_number"], input[id$="-end_number"]',
            function () {
                var $questionForm = $(this).closest(".djn-inline-form")
                // Only update if we have existing subquestions (after save)
                if (
                    $questionForm.find(
                        '.djn-group[data-inline-model="exams-listeningsubquestion"] .djn-inline-form:not(.djn-empty-form)',
                    ).length > 0
                ) {
                    updateListeningSubQuestions($questionForm)
                }
            },
        )

        // Initial update for all existing question forms
        $('.djn-group[data-inline-model="exams-listeningquestion"] .djn-inline-form:not(.djn-empty-form)').each(
            function () {
                updateListeningSubQuestions($(this))
            },
        )
    })

    // Handle dynamically added forms
    $(document).on("formset:added", (event, $row, formsetName) => {
        if (formsetName && formsetName.indexOf("questions") > -1) {
            // Set default values
            $row.find('select[id$="-question_type"]').val("mcq")
            $row.find('input[id$="-start_number"]').val("1")
            $row.find('input[id$="-end_number"]').val("1")

            // Bind events
            $row
                .find('select[id$="-question_type"], input[id$="-start_number"], input[id$="-end_number"]')
                .on("change", function () {
                    var $questionForm = $(this).closest(".djn-inline-form")
                    if (
                        $questionForm.find(
                            '.djn-group[data-inline-model="exams-listeningsubquestion"] .djn-inline-form:not(.djn-empty-form)',
                        ).length > 0
                    ) {
                        updateListeningSubQuestions($questionForm)
                    }
                })
        }
    })
})(window.jQuery)
