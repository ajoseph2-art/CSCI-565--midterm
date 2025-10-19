/* v1_without_jquery: render chessboard from chessboard.json using vanilla JS and provide move/reset. */

function render_chessboard() {
  fetch('chessboard.json')
    .then(response => response.json())
    .then(data => {
      const boardData = data.chessboard; // array of row objects a8..h1
      const container = document.getElementById('chessboard');
      let html = '<table aria-label="Chessboard"><tbody>';

      for (let row of boardData) {
        html += '<tr>';
        // Determine rank label from first key of object
        const firstKey = Object.keys(row)[0];
        const rank = firstKey.slice(1);
        html += '<th>' + rank + '</th>';
        for (let file of ['a','b','c','d','e','f','g','h']) {
          const key = file + rank;
          html += '<td id="' + key + '">' + row[key] + '</td>';
        }
        html += '</tr>';
      }

      // bottom file labels
      html += '<tr><th></th>';
      for (let file of ['a','b','c','d','e','f','g','h']) html += '<th>' + file + '</th>';
      html += '</tr>';

      html += '</tbody></table>';
      container.innerHTML = html;
    })
    .catch(err => {
      console.error('Failed to load chessboard.json', err);
    });
}

function movePiece() {
  const src = document.getElementById('src').value.trim();
  const dst = document.getElementById('dst').value.trim();
  if (!src || !dst) return alert('Please enter both source and destination squares (e.g. e2 e4)');

  const srcEl = document.getElementById(src);
  const dstEl = document.getElementById(dst);
  if (!srcEl || !dstEl) return alert('Invalid square id. Use format like e2.');

  dstEl.innerHTML = srcEl.innerHTML;
  srcEl.innerHTML = '&nbsp;';
}

function resetBoard() {
  window.location.reload();
}
