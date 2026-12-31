/*
 * Chips input for the tags of a location (#37).
 *
 * The hidden input named like the field holds the tags as a space separated
 * string, which is what the server expects. This script shows them as
 * removable Spectre chips and turns everything typed into the visible input
 * into new chips (Enter, comma or space adds, Backspace on an empty input
 * removes the last tag).
 */
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('input[data-tag-input]').forEach(function (input) {
        var name = input.getAttribute('data-tag-input');
        var hidden = input.form.elements[name];
        var chips = input.previousElementSibling;

        function tags() {
            return hidden.value ? hidden.value.split(' ') : [];
        }

        function write(newTags) {
            hidden.value = newTags.join(' ');
            render();
        }

        function render() {
            chips.innerHTML = '';
            tags().forEach(function (tag) {
                var chip = document.createElement('div');
                chip.className = 'chip';
                var content = document.createElement('span');
                content.className = 'chip-content';
                content.textContent = tag;
                var remove = document.createElement('a');
                remove.href = '#';
                remove.className = 'btn btn-clear';
                remove.setAttribute('aria-label', tag + ' entfernen');
                remove.addEventListener('click', function (event) {
                    event.preventDefault();
                    write(tags().filter(function (other) { return other !== tag; }));
                });
                chip.appendChild(content);
                chip.appendChild(remove);
                chips.appendChild(chip);
            });
        }

        function add() {
            // Tags are written in lower case, see the help text of the field.
            var newTags = input.value.toLowerCase().split(/\s+/).filter(Boolean);
            var current = tags();
            newTags.forEach(function (tag) {
                if (current.indexOf(tag) === -1) {
                    current.push(tag);
                }
            });
            input.value = '';
            write(current);
        }

        input.addEventListener('keydown', function (event) {
            if (event.key === 'Enter' || event.key === ',' || event.key === ' ') {
                event.preventDefault();
                add();
            } else if (event.key === 'Backspace' && !input.value && tags().length) {
                write(tags().slice(0, -1));
            }
        });
        input.addEventListener('change', add);

        render();
    });
});
