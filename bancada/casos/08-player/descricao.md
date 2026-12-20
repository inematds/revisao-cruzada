Mudança: estado do player de áudio das aulas (`Player`).

Regras do produto:
- `tocar` precisa de faixas; `pausar` só age se estiver tocando.
- `ajustar_volume(v)`: volume sempre entre 0 e 100 (valor fora é limitado). Volume acima de 0 tira o mudo.
- `alternar_mudo`: liga o mudo (volume 0); ao desligar, o volume volta ao que era antes do mudo.
- `proxima`: faixa seguinte. Ao passar da última: com `repetir=True` volta à primeira; com `repetir=False` fica na última e o estado vira "parado".
