<?php
// Classe pour traiter les fichiers iCalendar

class ICalendar {
    public static function parseICalUrl($url) {
        $icalData = file_get_contents($url);
        if ($icalData === false) {
            throw new Exception('Impossible de télécharger le calendrier');
        }
        return self::parseICalData($icalData);
    }

    public static function parseICalData($icalData) {
        $events = [];
        $lines = explode("\n", $icalData);
        $currentEvent = null;

        foreach ($lines as $line) {
            $line = trim($line);

            if ($line === 'BEGIN:VEVENT') {
                $currentEvent = [];
            } elseif ($line === 'END:VEVENT' && $currentEvent) {
                $events[] = $currentEvent;
                $currentEvent = null;
            } elseif ($currentEvent !== null) {
                if (strpos($line, ':') !== false) {
                    list($key, $value) = explode(':', $line, 2);
                    $key = trim($key);
                    $value = trim($value);
                    
                    // Supprimer les paramètres (ex: DTSTART;TZID=...)
                    if (strpos($key, ';') !== false) {
                        list($key) = explode(';', $key);
                    }
                    
                    $currentEvent[$key] = $value;
                }
            }
        }

        return $events;
    }

    public static function convertToDateTime($icalDateTime) {
        // Format: 20240621T100000Z ou 20240621
        if (strlen($icalDateTime) === 8) {
            return DateTime::createFromFormat('Ymd', $icalDateTime)->format('Y-m-d');
        }
        return DateTime::createFromFormat('YmdHis', substr($icalDateTime, 0, 15))->format('Y-m-d H:i:s');
    }
}
?>
